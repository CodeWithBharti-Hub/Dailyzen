# 🌿 DailyZen — Daily Routine Tracker

Ek complete Django website jo tumhari daily life ko organize karne mein madad karta hai.

## Features
- 😴 Sleep Tracker (Circadian rhythm science)
- 💪 Exercise Routine Log
- 🥗 Diet / Meal Reminder
- 💧 Water Tracker with hydration reminders
- 😊 Mood Tracker with 30-day chart
- 🧘 Breathing Timer (4-7-8 technique) — Dashboard pe
- 🍅 Pomodoro Work Timer — Dashboard pe
- 🔥 Daily Streak Counter
- 🏅 XP Points + Badges
- 🐣 Virtual Pet (Egg → Chick → Bird → Phoenix)
- 📔 Gratitude Journal (3 cheezein)
- 💬 Daily Quote — Dashboard pe
- ✅ Custom Tasks with Priority
- 📊 30-day Progress Charts
- 🎯 7/21/30 Day Challenges
- 🔔 Smart Multi-Alarms

## Setup Instructions

### 1. Python aur Django install karo
```
pip install -r requirements.txt
```

### 2. Database setup karo
```
python manage.py makemigrations
python manage.py migrate
```

### 3. Admin user banao (optional)
```
python manage.py createsuperuser
```

### 4. Server chalao
```
python manage.py runserver
```

### 5. Browser mein kholo
```
http://127.0.0.1:8000/
```

## VS Code mein kholne ka tarika
1. Zip extract karo
2. VS Code kholo
3. File > Open Folder > dailyzen folder select karo
4. Terminal mein upar ke commands chalao

## Tech Stack
- Backend: Python + Django
- Database: SQLite (already configured)
- Frontend: Pure HTML + CSS + JavaScript + Chart.js
- Fonts: Google Fonts (Syne + DM Sans)
