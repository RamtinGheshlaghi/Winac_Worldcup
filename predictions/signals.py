from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Match, Prediction

@receiver(post_save, sender=Match)
def update_user_points(sender, instance, **kwargs):
    """به محض پایان یافتن بازی، امتیاز تمام پیش‌بینی‌های آن بازی مجدداً محاسبه می‌شود"""
    if instance.status == 'finished':
        predictions = Prediction.objects.filter(match=instance)
        for pred in predictions:
            pred.points_earned = pred.calculate_points()
            pred.save()
