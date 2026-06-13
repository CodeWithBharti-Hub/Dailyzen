from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.http import JsonResponse
from django.utils import timezone
from django.db.models import Sum, Avg, Count
from datetime import date, timedelta
import json

from .models import *
from .forms import *

DAILY_QUOTES = [
    "Ek chhoti si mehnat har roz, badi kamyabi ka raasta hai. 🌟",
    "Zindagi mein aage badhne ke liye, pehle khud par bharosa karo. 💪",
    "Har naya din ek naya mauka hai — use waste mat karo! 🌅",
    "Consistency hi success ki asli chaabi hai. 🔑",
    "Apni sehat ka khayal rakho — yahi sabse badi daulat hai. 🏃",
    "Choti choti khushiyan ek badi zindagi banati hain. 😊",
    "Mushkilein aayen toh mushkuraakar samna karo. 🌺",
    "Aaj ka effort kal ka result ban jaata hai. 🎯",
]


def get_quote_for_today():
    day_of_year = date.today().timetuple().tm_yday
    return DAILY_QUOTES[day_of_year % len(DAILY_QUOTES)]


def landing(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'tracker/landing.html')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            UserProfile.objects.create(user=user)
            DailyStreak.objects.create(user=user)
            login(request, user)
            messages.success(request, f'Welcome {user.username}! Tumhara safar shuru hota hai aaj se! 🎉')
            return redirect('dashboard')
    else:
        form = RegisterForm()
    return render(request, 'tracker/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('dashboard')
    else:
        form = AuthenticationForm()
    return render(request, 'tracker/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('landing')


@login_required
def dashboard(request):
    user = request.user
    today = date.today()

    # Get or create profile
    profile, _ = UserProfile.objects.get_or_create(user=user)
    streak_obj, _ = DailyStreak.objects.get_or_create(user=user)

    # Today's data
    today_sleep = SleepLog.objects.filter(user=user, date=today).first()
    today_water, _ = WaterLog.objects.get_or_create(user=user, date=today, defaults={'glasses': 0, 'goal_glasses': 8})
    today_mood = MoodLog.objects.filter(user=user, date=today).first()
    today_meals = MealLog.objects.filter(user=user, date=today)
    today_exercise = ExerciseLog.objects.filter(user=user, date=today).first()
    pending_tasks = CustomTask.objects.filter(user=user, is_completed=False)[:5]
    active_challenges = Challenge.objects.filter(user=user, is_active=True)[:3]
    today_gratitude = GratitudeJournal.objects.filter(user=user, date=today).first()

    # Weekly chart data (last 7 days)
    week_data = []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        sleep = SleepLog.objects.filter(user=user, date=d).first()
        water = WaterLog.objects.filter(user=user, date=d).first()
        mood = MoodLog.objects.filter(user=user, date=d).first()
        week_data.append({
            'day': d.strftime('%a'),
            'sleep': sleep.duration_hours if sleep else 0,
            'water': water.glasses if water else 0,
            'mood': mood.mood if mood else 0,
        })

    context = {
        'profile': profile,
        'streak': streak_obj,
        'today_sleep': today_sleep,
        'today_water': today_water,
        'today_mood': today_mood,
        'today_meals': today_meals,
        'today_exercise': today_exercise,
        'pending_tasks': pending_tasks,
        'active_challenges': active_challenges,
        'today_gratitude': today_gratitude,
        'quote': get_quote_for_today(),
        'week_data': json.dumps(week_data),
        'today': today,
        'pet_stage': profile.get_pet_stage(),
        'badges': profile.get_badges(),
    }
    return render(request, 'tracker/dashboard.html', context)


# --- SLEEP ---
@login_required
def sleep_tracker(request):
    if request.method == 'POST':
        form = SleepLogForm(request.POST)
        if form.is_valid():
            log = form.save(commit=False)
            log.user = request.user
            # Calculate duration
            from datetime import datetime, timedelta
            bedtime = datetime.combine(date.today(), log.bedtime)
            wake = datetime.combine(date.today(), log.wake_time)
            if wake < bedtime:
                wake += timedelta(days=1)
            log.duration_hours = round((wake - bedtime).seconds / 3600, 1)
            log.save()
            _add_xp(request.user, 10, 'sleep')
            messages.success(request, f'Sleep log saved! {log.duration_hours} hours 😴')
            return redirect('sleep_tracker')
    else:
        form = SleepLogForm(initial={'date': date.today()})

    logs = SleepLog.objects.filter(user=request.user)[:14]
    avg_sleep = logs.aggregate(Avg('duration_hours'))['duration_hours__avg'] or 0
    return render(request, 'tracker/sleep.html', {'form': form, 'logs': logs, 'avg_sleep': round(avg_sleep, 1)})


# --- EXERCISE ---
@login_required
def exercise_tracker(request):
    if request.method == 'POST':
        form = ExerciseLogForm(request.POST)
        if form.is_valid():
            log = form.save(commit=False)
            log.user = request.user
            log.save()
            _add_xp(request.user, 15, 'exercise')
            messages.success(request, 'Exercise logged! 💪 Keep it up!')
            return redirect('exercise_tracker')
    else:
        form = ExerciseLogForm(initial={'date': date.today()})

    logs = ExerciseLog.objects.filter(user=request.user)[:14]
    total_mins = logs.aggregate(Sum('duration_minutes'))['duration_minutes__sum'] or 0
    return render(request, 'tracker/exercise.html', {'form': form, 'logs': logs, 'total_mins': total_mins})


# --- MEAL ---
@login_required
def meal_tracker(request):
    if request.method == 'POST':
        form = MealLogForm(request.POST)
        if form.is_valid():
            log = form.save(commit=False)
            log.user = request.user
            log.save()
            _add_xp(request.user, 5, 'meal')
            messages.success(request, 'Meal logged! 🥗 Sahi waqt par khaana bahut zaroori hai!')
            return redirect('meal_tracker')
    else:
        form = MealLogForm(initial={'date': date.today()})

    logs = MealLog.objects.filter(user=request.user)[:21]
    today_calories = MealLog.objects.filter(user=request.user, date=date.today()).aggregate(Sum('calories'))['calories__sum'] or 0
    return render(request, 'tracker/meal.html', {'form': form, 'logs': logs, 'today_calories': today_calories})


# --- WATER ---
@login_required
def water_tracker(request):
    today = date.today()
    water_log, created = WaterLog.objects.get_or_create(user=request.user, date=today, defaults={'glasses': 0, 'goal_glasses': 8})

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'add':
            water_log.glasses = min(water_log.glasses + 1, 20)
            water_log.save()
            if water_log.glasses == water_log.goal_glasses:
                _add_xp(request.user, 20, 'water_goal')
                messages.success(request, '🎉 Goal complete! Pani peene ka target achieve ho gaya!')
            return JsonResponse({'glasses': water_log.glasses, 'percent': water_log.percentage()})
        elif action == 'remove':
            water_log.glasses = max(0, water_log.glasses - 1)
            water_log.save()
            return JsonResponse({'glasses': water_log.glasses, 'percent': water_log.percentage()})
        elif action == 'set_goal':
            goal = int(request.POST.get('goal', 8))
            water_log.goal_glasses = goal
            water_log.save()
            return JsonResponse({'goal': goal})

    week_logs = []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        wl = WaterLog.objects.filter(user=request.user, date=d).first()
        week_logs.append({'day': d.strftime('%a'), 'glasses': wl.glasses if wl else 0})

    return render(request, 'tracker/water.html', {'water_log': water_log, 'week_logs': json.dumps(week_logs)})


# --- MOOD ---
@login_required
def mood_tracker(request):
    if request.method == 'POST':
        form = MoodLogForm(request.POST)
        if form.is_valid():
            log = form.save(commit=False)
            log.user = request.user
            log.save()
            _add_xp(request.user, 5, 'mood')
            messages.success(request, 'Mood logged! 😊 Apni feelings track karna important hai!')
            return redirect('mood_tracker')
    else:
        form = MoodLogForm(initial={'date': date.today()})

    logs = MoodLog.objects.filter(user=request.user)[:30]
    mood_data = [{'date': l.date.strftime('%d %b'), 'mood': l.mood, 'emoji': l.get_mood_emoji()} for l in logs]
    return render(request, 'tracker/mood.html', {'form': form, 'logs': logs, 'mood_data': json.dumps(list(reversed(mood_data)))})


# --- GRATITUDE ---
@login_required
def gratitude_journal(request):
    if request.method == 'POST':
        form = GratitudeForm(request.POST)
        if form.is_valid():
            log = form.save(commit=False)
            log.user = request.user
            log.save()
            _add_xp(request.user, 10, 'gratitude')
            messages.success(request, 'Shukar ada kiya! 📔 Gratitude se zindagi roshan hoti hai!')
            return redirect('gratitude')
    else:
        form = GratitudeForm(initial={'date': date.today()})

    logs = GratitudeJournal.objects.filter(user=request.user)[:14]
    return render(request, 'tracker/gratitude.html', {'form': form, 'logs': logs})


# --- TASKS ---
@login_required
def tasks(request):
    if request.method == 'POST':
        form = CustomTaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.user = request.user
            task.save()
            messages.success(request, 'Task added! ✅')
            return redirect('tasks')
    else:
        form = CustomTaskForm()

    pending = CustomTask.objects.filter(user=request.user, is_completed=False)
    completed = CustomTask.objects.filter(user=request.user, is_completed=True)[:10]
    return render(request, 'tracker/tasks.html', {'form': form, 'pending': pending, 'completed': completed})


@login_required
def complete_task(request, task_id):
    task = get_object_or_404(CustomTask, id=task_id, user=request.user)
    task.is_completed = True
    task.completed_at = timezone.now()
    task.save()
    _add_xp(request.user, 10, 'task')
    return JsonResponse({'status': 'ok'})


@login_required
def delete_task(request, task_id):
    task = get_object_or_404(CustomTask, id=task_id, user=request.user)
    task.delete()
    return JsonResponse({'status': 'ok'})


# --- CHALLENGES ---
@login_required
def challenges(request):
    if request.method == 'POST':
        form = ChallengeForm(request.POST)
        if form.is_valid():
            challenge = form.save(commit=False)
            challenge.user = request.user
            challenge.save()
            messages.success(request, f'Challenge shuru! 🎯 {challenge.challenge_type} din ki journey!')
            return redirect('challenges')
    else:
        form = ChallengeForm(initial={'start_date': date.today()})

    active = Challenge.objects.filter(user=request.user, is_active=True)
    completed = Challenge.objects.filter(user=request.user, is_active=False)[:5]
    return render(request, 'tracker/challenges.html', {'form': form, 'active': active, 'completed': completed})


@login_required
def check_in_challenge(request, challenge_id):
    challenge = get_object_or_404(Challenge, id=challenge_id, user=request.user)
    challenge.days_completed = min(challenge.days_completed + 1, challenge.challenge_type)
    if challenge.days_completed >= challenge.challenge_type:
        challenge.is_active = False
        _add_xp(request.user, 100, 'challenge_complete')
        messages.success(request, f'🏆 Challenge complete! {challenge.title} — Tumne kar dikhaya!')
    challenge.save()
    return JsonResponse({'days': challenge.days_completed, 'percent': challenge.progress_percent(), 'active': challenge.is_active})


# --- ALARMS ---
@login_required
def alarms(request):
    if request.method == 'POST':
        form = SmartAlarmForm(request.POST)
        if form.is_valid():
            alarm = form.save(commit=False)
            alarm.user = request.user
            alarm.save()
            messages.success(request, 'Alarm set! 🔔')
            return redirect('alarms')
    else:
        form = SmartAlarmForm()

    user_alarms = SmartAlarm.objects.filter(user=request.user)
    return render(request, 'tracker/alarms.html', {'form': form, 'alarms': user_alarms})


@login_required
def toggle_alarm(request, alarm_id):
    alarm = get_object_or_404(SmartAlarm, id=alarm_id, user=request.user)
    alarm.is_active = not alarm.is_active
    alarm.save()
    return JsonResponse({'is_active': alarm.is_active})


@login_required
def delete_alarm(request, alarm_id):
    alarm = get_object_or_404(SmartAlarm, id=alarm_id, user=request.user)
    alarm.delete()
    return JsonResponse({'status': 'ok'})


# --- STREAK CHECK-IN ---
@login_required
def daily_checkin(request):
    today = date.today()
    streak_obj, _ = DailyStreak.objects.get_or_create(user=request.user)
    profile, _ = UserProfile.objects.get_or_create(user=request.user)

    if streak_obj.last_check_in == today:
        return JsonResponse({'status': 'already', 'streak': streak_obj.current_streak})

    yesterday = today - timedelta(days=1)
    if streak_obj.last_check_in == yesterday:
        streak_obj.current_streak += 1
    else:
        streak_obj.current_streak = 1

    streak_obj.last_check_in = today
    streak_obj.total_check_ins += 1
    if streak_obj.current_streak > streak_obj.longest_streak:
        streak_obj.longest_streak = streak_obj.current_streak
    streak_obj.save()

    _add_xp(request.user, 5, 'checkin')

    # Badge checks
    if streak_obj.current_streak >= 7:
        profile.add_badge('7_day_streak')
    if streak_obj.current_streak >= 21:
        profile.add_badge('21_day_streak')
    if streak_obj.current_streak >= 30:
        profile.add_badge('30_day_streak')

    return JsonResponse({'status': 'ok', 'streak': streak_obj.current_streak, 'xp': profile.xp_points})


# --- PROGRESS ---
@login_required
def progress(request):
    user = request.user
    today = date.today()
    profile, _ = UserProfile.objects.get_or_create(user=user)
    streak_obj, _ = DailyStreak.objects.get_or_create(user=user)

    # Last 30 days data
    chart_data = []
    for i in range(29, -1, -1):
        d = today - timedelta(days=i)
        sleep = SleepLog.objects.filter(user=user, date=d).first()
        water = WaterLog.objects.filter(user=user, date=d).first()
        mood = MoodLog.objects.filter(user=user, date=d).first()
        exercise = ExerciseLog.objects.filter(user=user, date=d).first()
        chart_data.append({
            'date': d.strftime('%d %b'),
            'sleep': sleep.duration_hours if sleep else 0,
            'water': water.glasses if water else 0,
            'mood': mood.mood if mood else 0,
            'exercise': exercise.duration_minutes if exercise else 0,
        })

    context = {
        'profile': profile,
        'streak': streak_obj,
        'chart_data': json.dumps(chart_data),
        'badges': profile.get_badges(),
        'pet_stage': profile.get_pet_stage(),
        'total_sleep_logs': SleepLog.objects.filter(user=user).count(),
        'total_exercise_logs': ExerciseLog.objects.filter(user=user).count(),
        'total_meal_logs': MealLog.objects.filter(user=user).count(),
        'total_tasks_done': CustomTask.objects.filter(user=user, is_completed=True).count(),
    }
    return render(request, 'tracker/progress.html', context)


def _add_xp(user, points, reason):
    profile, _ = UserProfile.objects.get_or_create(user=user)
    profile.add_xp(points)
