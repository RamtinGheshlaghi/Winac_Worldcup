import os
import django
from datetime import datetime
import pytz

# تنظیمات محیطی جنگو
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from predictions.models import Team, Match

def populate_database():
    print("⏳ در حال وارد کردن اطلاعات تیم‌ها و بازی‌های جام جهانی ۲۰۲۶...")

    # ۱. تعریف تیم‌ها و کدهای پرچم استاندارد (Flag Codes)
    teams_data = [
        {"name": "مکزیک", "flag": "mx"},
        {"name": "آفریقای جنوبی", "flag": "za"},
        {"name": "کره جنوبی", "flag": "kr"},
        {"name": "چک", "flag": "cz"},
        {"name": "قطر", "flag": "qa"},
        {"name": "سوئیس", "flag": "ch"},
        {"name": "برزیل", "flag": "br"},
        {"name": "مراکش", "flag": "ma"},
        {"name": "آلمان", "flag": "de"},
        {"name": "کوراسائو", "flag": "cw"},
        {"name": "هلند", "flag": "nl"},
        {"name": "ژاپن", "flag": "jp"},
    ]

    teams_dict = {}
    for t in teams_data:
        team, created = Team.objects.get_or_create(name=t["name"], defaults={"flag_code": t["flag"]})
        teams_dict[t["name"]] = team
        if created:
            print(f"✅ تیم {t['name']} ساخته شد.")

    # ۲. تعریف بازی‌های واقعی جام جهانی ۲۰۲۶ با ساعت رسمی ایران (Asia/Tehran)
    tehran_tz = pytz.timezone('Asia/Tehran')

    matches_data = [
        {
            "home": "مکزیک", "away": "آفریقای جنوبی",
            "time": datetime(2026, 6, 11, 22, 30), # ساعت فرضی مناسب پخش
            "stadium": "استادیوم آزتکا (مکزیکوسیتی)"
        },
        {
            "home": "کره جنوبی", "away": "چک",
            "time": datetime(2026, 6, 12, 1, 30),
            "stadium": "استادیوم لس آنجلس"
        },
        {
            "home": "قطر", "away": "سوئیس",
            "time": datetime(2026, 6, 13, 19, 0),
            "stadium": "استادیوم سن خوزه"
        },
        {
            "home": "برزیل", "away": "مراکش",
            "time": datetime(2026, 6, 13, 22, 0),
            "stadium": "استادیوم نیویورک نیوجرسی"
        },
        {
            "home": "آلمان", "away": "کوراسائو",
            "time": datetime(2026, 6, 13, 10, 0),
            "stadium": "استادیوم بوستون"
        },
        {
            "home": "هلند", "away": "ژاپن",
            "time": datetime(2026, 6, 14, 13, 0),
            "stadium": "استادیوم دالاس"
        }
    ]

    for m in matches_data:
        home_team = teams_dict[m["home"]]
        away_team = teams_dict[m["away"]]
        localized_time = tehran_tz.localize(m["time"])

        match, created = Match.objects.get_or_create(
            home_team=home_team,
            away_team=away_team,
            start_time=localized_time,
            defaults={"stadium": m["stadium"], "status": "scheduled"}
        )
        if created:
            print(f"⚽ بازی {m['home']} - {m['away']} ثبت شد.")

    print("🎉 تمامی اطلاعات با موفقیت وارد دیتابیس شدند!")

if __name__ == "__main__":
    populate_database()
