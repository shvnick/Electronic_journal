from django import forms
from django.utils import timezone
from .models import StudyGroup, Enrollment, Lesson
from users.models import User

class LessonForm(forms.Form):
    DAY_CHOICES = [
        (0, 'Понедельник'),
        (1, 'Вторник'),
        (2, 'Среда'),
        (3, 'Четверг'),
        (4, 'Пятница'),
        (5, 'Суббота'),
        (6, 'Воскресенье'),
    ]
    
    day_of_week = forms.ChoiceField(
        choices=DAY_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='День недели'
    )
    start_date = forms.DateField(
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        }),
        label='Начальная дата'
    )
    end_date = forms.DateField(
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        }),
        label='Конечная дата'
    )
    start_time = forms.TimeField(
        widget=forms.TimeInput(attrs={
            'class': 'form-control',
            'type': 'time'
        }),
        label='Время начала'
    )
    duration = forms.IntegerField(
        initial=45,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'min': '1'
        }),
        label='Длительность (минуты)'
    )

class StudyGroupForm(forms.ModelForm):
    class Meta:
        model = StudyGroup
        fields = ['name', 'color', 'description', 'teacher', 'branch', 'grade', 'subject', 'academic_period']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'color': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'teacher': forms.Select(attrs={'class': 'form-select'}),
            'branch': forms.Select(attrs={'class': 'form-select'}),
            'grade': forms.Select(attrs={'class': 'form-select'}),
            'subject': forms.Select(attrs={'class': 'form-select'}),
            'academic_period': forms.Select(attrs={'class': 'form-select'}),
        }
        labels = {
            'name': 'Название группы',
            'color': 'Цвет группы',
            'description': 'Описание',
            'teacher': 'Учитель',
            'branch': 'Филиал',
            'grade': 'Класс',
            'subject': 'Предмет',
            'academic_period': 'Учебный период',
        }

class EnrollmentForm(forms.ModelForm):
    class Meta:
        model = Enrollment
        fields = ['join_date', 'leave_date']
        widgets = {
            'join_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'leave_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
        }
        labels = {
            'join_date': 'Дата вступления',
            'leave_date': 'Дата выхода',
        }

class LessonFormEdit(forms.ModelForm):
    class Meta:
        model = Lesson
        fields = ['topic', 'date', 'start_time', 'duration', 'work_form', 'homework']
        widgets = {
            'topic': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Тема урока'
            }),
            'date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'start_time': forms.TimeInput(attrs={
                'class': 'form-control',
                'type': 'time'
            }),
            'duration': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1'
            }),
            'work_form': forms.Select(attrs={
                'class': 'form-select'
            }),
            'homework': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Домашнее задание'
            }),
        }
        labels = {
            'topic': 'Тема урока',
            'date': 'Дата урока',
            'start_time': 'Время начала',
            'duration': 'Длительность (минуты)',
            'work_form': 'Форма работы',
            'homework': 'Домашнее задание',
        }

class AddStudentForm(forms.Form):
    student = forms.ModelChoiceField(
        queryset=User.objects.filter(role='student'),
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Выберите ученика'
    )
    join_date = forms.DateField(
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        }),
        label='Дата вступления',
        initial=timezone.now().date
    )
