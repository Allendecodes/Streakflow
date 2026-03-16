from django import forms
from .models import Task, CATEGORY_CHOICES


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['title', 'category', 'scheduled_time', 'duration_minutes', 'date']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'What will you accomplish?',
                'autocomplete': 'off',
            }),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'scheduled_time': forms.TimeInput(attrs={
                'class': 'form-input',
                'type': 'time',
            }),
            'duration_minutes': forms.NumberInput(attrs={
                'class': 'form-input',
                'min': 5,
                'max': 480,
            }),
            'date': forms.DateInput(attrs={
                'class': 'form-input',
                'type': 'date',
            }),
        }
