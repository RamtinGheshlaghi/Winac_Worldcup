from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.db.models import Sum
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
import json

from .models import Match, Prediction, Team

# ==========================================================================
# بخش اول: مدیریت صفحات و احراز هویت (تغییرات جدید)
# ==========================================================================

def home_view(request):
    """نمایش صفحه اصلی مسابقه (فقط برای کاربران لاگین شده)"""
    if not request.user.is_authenticated:
        return redirect('login')  # هدایت خودکار کاربران مهمان به صفحه ورود
    return render(request, 'index.html')


def login_view(request):
    """صفحه ورود مجزا"""
    if request.user.is_authenticated:
        return redirect('home')
        
    error = None
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            error = "نام کاربری (کد پرسنلی) یا رمز عبور اشتباه است."
            
    return render(request, 'login.html', {'error': error})


def register_view(request):
    """صفحه ثبت‌نام مجزا"""
    if request.user.is_authenticated:
        return redirect('home')
        
    error = None
    if request.method == 'POST':
        username = request.POST.get('username')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        password = request.POST.get('password')
        
        if not username or not password or not first_name or not last_name:
            error = "پر کردن تمامی فیلدها الزامی است."
        elif User.objects.filter(username=username).exists():
            error = "این نام کاربری (کد پرسنلی) قبلاً ثبت‌نام شده است."
        else:
            # ایجاد کاربر جدید و ورود خودکار
            user = User.objects.create_user(
                username=username,
                password=password,
                first_name=first_name,
                last_name=last_name
            )
            login(request, user)
            return redirect('home')
            
    return render(request, 'register.html', {'error': error})


def logout_view(request):
    """خروج از حساب کاربری"""
    logout(request)
    return redirect('login')


# ==========================================================================
# بخش دوم: دریافت بازی‌ها، ثبت پیش‌بینی و جدول رده‌بندی (بدون تغییر)
# ==========================================================================

def get_matches(request):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'ابتدا باید وارد حساب خود شوید.'}, status=401)
    
    matches = Match.objects.all().order_by('start_time')
    matches_list = []
    for match in matches:
        user_pred = Prediction.objects.filter(user=request.user, match=match).first()
        match_data = {
            'id': match.id,
            'home': match.home_team.name,
            'away': match.away_team.name,
            'cH': match.home_team.flag_code,
            'cA': match.away_team.flag_code,
            'time': match.start_time.isoformat(),
            'place': match.stadium or 'نامشخص',
            'status': match.status,
            'is_open': match.is_prediction_open,
            'real_home_score': match.home_score,
            'real_away_score': match.away_score,
            'my_home_score': user_pred.predicted_home_score if user_pred else None,
            'my_away_score': user_pred.predicted_away_score if user_pred else None,
            'points_earned': user_pred.points_earned if user_pred else 0,
        }
        matches_list.append(match_data)
    return JsonResponse({'matches': matches_list})


@csrf_exempt
def submit_prediction(request, match_id):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'ابتدا باید وارد حساب خود شوید.'}, status=401)
    
    if request.method != 'POST':
        return JsonResponse({'error': 'متد ارسالی باید POST باشد.'}, status=405)
    
    match = get_object_or_404(Match, id=match_id)
    if not match.is_prediction_open:
        return JsonResponse({'error': 'فرصت پیش‌بینی این بازی به پایان رسیده است.'}, status=400)
    
    try:
        data = json.loads(request.body)
        pred_home = int(data.get('home_score'))
        pred_away = int(data.get('away_score'))
    except (ValueError, TypeError, json.JSONDecodeError):
        return JsonResponse({'error': 'اطلاعات ارسالی نامعتبر است.'}, status=400)
    
    prediction, created = Prediction.objects.update_or_create(
        user=request.user, match=match,
        defaults={'predicted_home_score': pred_home, 'predicted_away_score': pred_away}
    )
    return JsonResponse({'message': 'پیش‌بینی شما با موفقیت ثبت شد.'})


def leaderboard_view(request):
    users_scores = User.objects.annotate(
        total_points=Sum('predictions__points_earned')
    ).order_by('-total_points')[:20]
    
    leaderboard_data = []
    for index, user in enumerate(users_scores, start=1):
        leaderboard_data.append({
            'rank': index,
            'name': f"{user.first_name} {user.last_name}".strip() or user.username,
            'points': user.total_points or 0
        })
    return JsonResponse({'leaderboard': leaderboard_data})
