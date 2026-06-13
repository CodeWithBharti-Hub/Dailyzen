from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import *


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-input'


class SleepLogForm(forms.ModelForm):
    class Meta:
        model = SleepLog
        fields = ['date', 'bedtime', 'wake_time', 'quality', 'notes']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-input'}),
            'bedtime': forms.TimeInput(attrs={'type': 'time', 'class': 'form-input'}),
            'wake_time': forms.TimeInput(attrs={'type': 'time', 'class': 'form-input'}),
            'quality': forms.Select(attrs={'class': 'form-input'}),
            'notes': forms.Textarea(attrs={'class': 'form-input', 'rows': 2}),
        }


class ExerciseLogForm(forms.ModelForm):
    class Meta:
        model = ExerciseLog
        fields = ['date', 'exercise_type', 'duration_minutes', 'calories_burned', 'notes']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-input'}),
            'exercise_type': forms.Select(attrs={'class': 'form-input'}),
            'duration_minutes': forms.NumberInput(attrs={'class': 'form-input', 'min': 1}),
            'calories_burned': forms.NumberInput(attrs={'class': 'form-input', 'min': 0}),
            'notes': forms.Textarea(attrs={'class': 'form-input', 'rows': 2}),
        }


class MealLogForm(forms.ModelForm):
    class Meta:
        model = MealLog
        fields = ['date', 'meal_type', 'meal_name', 'calories', 'time_eaten', 'notes']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-input'}),
            'meal_type': forms.Select(attrs={'class': 'form-input'}),
            'meal_name': forms.TextInput(attrs={'class': 'form-input'}),
            'calories': forms.NumberInput(attrs={'class': 'form-input', 'min': 0}),
            'time_eaten': forms.TimeInput(attrs={'type': 'time', 'class': 'form-input'}),
            'notes': forms.Textarea(attrs={'class': 'form-input', 'rows': 2}),
        }


class WaterLogForm(forms.ModelForm):
    class Meta:
        model = WaterLog
        fields = ['date', 'glasses', 'goal_glasses']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-input'}),
            'glasses': forms.NumberInput(attrs={'class': 'form-input', 'min': 0}),
            'goal_glasses': forms.NumberInput(attrs={'class': 'form-input', 'min': 1}),
        }


class MoodLogForm(forms.ModelForm):
    class Meta:
        model = MoodLog
        fields = ['date', 'mood', 'notes']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-input'}),
            'mood': forms.Select(attrs={'class': 'form-input'}),
            'notes': forms.Textarea(attrs={'class': 'form-input', 'rows': 2}),
        }


class GratitudeForm(forms.ModelForm):
    class Meta:
        model = GratitudeJournal
        fields = ['date', 'item1', 'item2', 'item3']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-input'}),
            'item1': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Pehli cheez...'}),
            'item2': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Doosri cheez...'}),
            'item3': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Teesri cheez...'}),
        }


class CustomTaskForm(forms.ModelForm):
    class Meta:
        model = CustomTask
        fields = ['title', 'description', 'priority', 'due_date', 'due_time']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-input'}),
            'description': forms.Textarea(attrs={'class': 'form-input', 'rows': 2}),
            'priority': forms.Select(attrs={'class': 'form-input'}),
            'due_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-input'}),
            'due_time': forms.TimeInput(attrs={'type': 'time', 'class': 'form-input'}),
        }


class ChallengeForm(forms.ModelForm):
    class Meta:
        model = Challenge
        fields = ['title', 'challenge_type', 'start_date']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-input'}),
            'challenge_type': forms.Select(attrs={'class': 'form-input'}),
            'start_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-input'}),
        }


class SmartAlarmForm(forms.ModelForm):
    class Meta:
        model = SmartAlarm
        fields = ['label', 'alarm_time', 'repeat_days', 'is_active']
        widgets = {
            'label': forms.TextInput(attrs={'class': 'form-input'}),
            'alarm_time': forms.TimeInput(attrs={'type': 'time', 'class': 'form-input'}),
            'repeat_days': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'mon,tue,wed,thu,fri'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-checkbox'}),
        }
