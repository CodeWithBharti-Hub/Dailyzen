from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import json


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    avatar_choice = models.CharField(max_length=20, default='egg')
    xp_points = models.IntegerField(default=0)
    level = models.IntegerField(default=1)
    current_streak = models.IntegerField(default=0)
    longest_streak = models.IntegerField(default=0)
    last_active_date = models.DateField(null=True, blank=True)
    badges = models.TextField(default='[]')

    def get_badges(self):
        return json.loads(self.badges)

    def add_badge(self, badge):
        b = self.get_badges()
        if badge not in b:
            b.append(badge)
            self.badges = json.dumps(b)
            self.save()

    def add_xp(self, points):
        self.xp_points += points
        self.level = (self.xp_points // 100) + 1
        self.save()

    def get_pet_stage(self):
        if self.xp_points < 50:
            return 'egg'
        elif self.xp_points < 200:
            return 'chick'
        elif self.xp_points < 500:
            return 'bird'
        else:
            return 'phoenix'

    def __str__(self):
        return f"{self.user.username}'s Profile"


class SleepLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sleep_logs')
    date = models.DateField(default=timezone.now)
    bedtime = models.TimeField()
    wake_time = models.TimeField()
    duration_hours = models.FloatField(default=0)
    quality = models.IntegerField(default=3, choices=[(i, i) for i in range(1, 6)])
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date']


class ExerciseLog(models.Model):
    EXERCISE_TYPES = [
        ('cardio', 'Cardio'), ('strength', 'Strength'),
        ('yoga', 'Yoga'), ('sports', 'Sports'),
        ('walk', 'Walk'), ('other', 'Other'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='exercise_logs')
    date = models.DateField(default=timezone.now)
    exercise_type = models.CharField(max_length=20, choices=EXERCISE_TYPES)
    duration_minutes = models.IntegerField()
    calories_burned = models.IntegerField(default=0)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date']


class MealLog(models.Model):
    MEAL_TYPES = [
        ('breakfast', 'Breakfast'), ('lunch', 'Lunch'),
        ('dinner', 'Dinner'), ('snack', 'Snack'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='meal_logs')
    date = models.DateField(default=timezone.now)
    meal_type = models.CharField(max_length=20, choices=MEAL_TYPES)
    meal_name = models.CharField(max_length=200)
    calories = models.IntegerField(default=0)
    time_eaten = models.TimeField()
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date', 'time_eaten']


class WaterLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='water_logs')
    date = models.DateField(default=timezone.now)
    glasses = models.IntegerField(default=0)
    goal_glasses = models.IntegerField(default=8)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date']
        unique_together = ['user', 'date']

    def percentage(self):
        if self.goal_glasses == 0:
            return 0
        return min(100, int((self.glasses / self.goal_glasses) * 100))


class MoodLog(models.Model):
    MOOD_CHOICES = [(1, 'Sad'), (2, 'Anxious'), (3, 'Neutral'), (4, 'Happy'), (5, 'Amazing')]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='mood_logs')
    date = models.DateField(default=timezone.now)
    mood = models.IntegerField(choices=MOOD_CHOICES)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date']

    def get_mood_emoji(self):
        emojis = {1: '😢', 2: '😟', 3: '😐', 4: '😊', 5: '🤩'}
        return emojis.get(self.mood, '😐')


class GratitudeJournal(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='gratitude_logs')
    date = models.DateField(default=timezone.now)
    item1 = models.CharField(max_length=300)
    item2 = models.CharField(max_length=300, blank=True)
    item3 = models.CharField(max_length=300, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date']


class CustomTask(models.Model):
    PRIORITY_CHOICES = [('low', 'Low'), ('medium', 'Medium'), ('high', 'High')]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tasks')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    due_date = models.DateField(null=True, blank=True)
    due_time = models.TimeField(null=True, blank=True)
    is_completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']


class Challenge(models.Model):
    CHALLENGE_TYPES = [(7, '7-Day Sprint'), (21, '21-Day Habit'), (30, '30-Day Master')]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='challenges')
    title = models.CharField(max_length=200)
    challenge_type = models.IntegerField(choices=CHALLENGE_TYPES, default=21)
    start_date = models.DateField(default=timezone.now)
    is_active = models.BooleanField(default=True)
    days_completed = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def end_date(self):
        from datetime import timedelta
        return self.start_date + timedelta(days=self.challenge_type)

    def progress_percent(self):
        return min(100, int((self.days_completed / self.challenge_type) * 100))


class SmartAlarm(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='alarms')
    label = models.CharField(max_length=100)
    alarm_time = models.TimeField()
    repeat_days = models.CharField(max_length=50, default='mon,tue,wed,thu,fri')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)


class DailyStreak(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='streak')
    current_streak = models.IntegerField(default=0)
    longest_streak = models.IntegerField(default=0)
    last_check_in = models.DateField(null=True, blank=True)
    total_check_ins = models.IntegerField(default=0)
