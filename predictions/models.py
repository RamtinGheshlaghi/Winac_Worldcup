from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta

class Team(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name="نام تیم")
    flag_code = models.CharField(max_length=10, verbose_name="کد پرچم (مثلا ir یا br)")

    class Meta:
        verbose_name = "تیم"
        verbose_name_plural = "تیم‌ها"

    def __str__(self):
        return self.name


class Match(models.Model):
    STATUS_CHOICES = [
        ('scheduled', 'برنامه‌ریزی شده'),
        ('live', 'در حال برگزاری'),
        ('finished', 'پایان یافته'),
    ]

    home_team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='home_matches', verbose_name="تیم میزبان")
    away_team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='away_matches', verbose_name="تیم مهمان")
    start_time = models.DateTimeField(verbose_name="زمان شروع بازی")
    stadium = models.CharField(max_length=200, blank=True, null=True, verbose_name="استادیوم")
    
    # نتایج واقعی بازی
    home_score = models.IntegerField(blank=True, null=True, verbose_name="گل‌های واقعی میزبان")
    away_score = models.IntegerField(blank=True, null=True, verbose_name="گل‌های واقعی مهمان")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='scheduled', verbose_name="وضعیت بازی")

    class Meta:
        verbose_name = "مسابقه"
        verbose_name_plural = "مسابقات"

    @property
    def is_prediction_open(self):
        """بررسی اینکه آیا تا شروع بازی بیش از ۱۵ دقیقه باقی مانده است یا خیر"""
        return timezone.now() < self.start_time - timedelta(minutes=15)

    def __str__(self):
        return f"{self.home_team} - {self.away_team} ({timezone.localtime(self.start_time).strftime('%Y-%m-%d %H:%M')})"


class Prediction(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='predictions', verbose_name="کاربر")
    match = models.ForeignKey(Match, on_delete=models.CASCADE, related_name='predictions', verbose_name="مسابقه")
    predicted_home_score = models.IntegerField(verbose_name="پیش‌بینی گل میزبان")
    predicted_away_score = models.IntegerField(verbose_name="پیش‌بینی گل مهمان")
    points_earned = models.IntegerField(default=0, verbose_name="امتیاز کسب شده")
    submitted_at = models.DateTimeField(auto_now=True, verbose_name="زمان ثبت/ویرایش")

    class Meta:
        unique_together = ('user', 'match')
        verbose_name = "پیش‌بینی"
        verbose_name_plural = "پیش‌بینی‌ها"

    def calculate_points(self):
        """محاسبه دقیق امتیازات بر اساس قوانین مسابقه"""
        if self.match.status != 'finished' or self.match.home_score is None or self.match.away_score is None:
            return 0

        act_h = self.match.home_score
        act_a = self.match.away_score
        pred_h = self.predicted_home_score
        pred_a = self.predicted_away_score

        # ۱. حدس کاملاً دقیق تفاضل و تعداد گل‌ها (۵ امتیاز)
        if act_h == pred_h and act_a == pred_a:
            return 5

        # ۲. حدس درست نتیجه (برد/باخت/مساوی) بدون نتیجه دقیق (۲ امتیاز)
        actual_diff = act_h - act_a
        predicted_diff = pred_h - pred_a

        if (actual_diff > 0 and predicted_diff > 0) or \
           (actual_diff < 0 and predicted_diff < 0) or \
           (actual_diff == 0 and predicted_diff == 0):
            return 2

        return 0

    def save(self, *args, **kwargs):
        # محاسبه خودکار امتیاز در صورت پایان بازی هنگام ذخیره‌سازی
        if self.match.status == 'finished':
            self.points_earned = self.calculate_points()
        super().save(*args, **kwargs)
