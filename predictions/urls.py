from django.urls import path
from . import views

urlpatterns = [
    # ۱. صفحات اصلی (رندر کردن قالب‌های HTML)
    path('', views.home_view, name='home'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    
    # ۲. مسیرهای API برای دریافت اطلاعات مسابقه و ثبت پیش‌بینی‌ها
    path('api/matches/', views.get_matches, name='get_matches'),
    path('api/matches/<int:match_id>/predict/', views.submit_prediction, name='predict'),
    path('api/leaderboard/', views.leaderboard_view, name='leaderboard'),
]
