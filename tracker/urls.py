from django.urls import path
from . import views

urlpatterns = [
    path('', views.landing, name='landing'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('sleep/', views.sleep_tracker, name='sleep_tracker'),
    path('exercise/', views.exercise_tracker, name='exercise_tracker'),
    path('meal/', views.meal_tracker, name='meal_tracker'),
    path('water/', views.water_tracker, name='water_tracker'),
    path('mood/', views.mood_tracker, name='mood_tracker'),
    path('gratitude/', views.gratitude_journal, name='gratitude'),
    path('tasks/', views.tasks, name='tasks'),
    path('tasks/complete/<int:task_id>/', views.complete_task, name='complete_task'),
    path('tasks/delete/<int:task_id>/', views.delete_task, name='delete_task'),
    path('challenges/', views.challenges, name='challenges'),
    path('challenges/checkin/<int:challenge_id>/', views.check_in_challenge, name='check_in_challenge'),
    path('alarms/', views.alarms, name='alarms'),
    path('alarms/toggle/<int:alarm_id>/', views.toggle_alarm, name='toggle_alarm'),
    path('alarms/delete/<int:alarm_id>/', views.delete_alarm, name='delete_alarm'),
    path('checkin/', views.daily_checkin, name='daily_checkin'),
    path('progress/', views.progress, name='progress'),
]
