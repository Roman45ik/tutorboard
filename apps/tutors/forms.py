from django import forms
from .models import TutorProfile, Review, Subject


class TutorProfileForm(forms.ModelForm):
    """Форма создания/редактирования профиля репетитора"""

    class Meta:
        model = TutorProfile
        fields = [
            'title', 'photo', 'about', 'education',
            'experience_years', 'experience_description',
            'subjects', 'teaching_format', 'platforms',
            'price_per_hour', 'phone', 'email', 'telegram'
        ]
        widgets = {
            'about': forms.Textarea(attrs={'rows': 5, 'class': 'form-control'}),
            'experience_description': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'subjects': forms.CheckboxSelectMultiple(),
            'platforms': forms.CheckboxSelectMultiple(),
            'title': forms.TextInput(
                attrs={'class': 'form-control', 'placeholder': 'Например: Опытный репетитор по математике'}),
            'education': forms.Select(attrs={'class': 'form-select'}),
            'teaching_format': forms.Select(attrs={'class': 'form-select'}),
            'experience_years': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'placeholder': '0'}),
            'price_per_hour': forms.NumberInput(
                attrs={'class': 'form-control', 'min': 0, 'step': '0.01', 'placeholder': '1000'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+7 (999) 123-45-67'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'example@mail.com'}),
            'telegram': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '@username'}),
        }
        labels = {
            'title': 'Заголовок объявления',
            'photo': 'Фото профиля',
            'about': 'О себе',
            'education': 'Образование',
            'experience_years': 'Лет опыта',
            'experience_description': 'Описание опыта работы',
            'subjects': 'Предметы для преподавания',
            'teaching_format': 'Формат занятий',
            'platforms': 'Платформы для занятий',
            'price_per_hour': 'Цена за час (₽)',
            'phone': 'Телефон',
            'email': 'Email',
            'telegram': 'Telegram',
        }
        help_texts = {
            'about': 'Расскажите о своем опыте, методике преподавания и подходе к ученикам',
            'telegram': 'Введите ваш Telegram username без @',
        }


class ReviewForm(forms.ModelForm):
    """Форма для отзыва"""

    class Meta:
        model = Review
        fields = ['rating', 'text']
        widgets = {
            'text': forms.Textarea(attrs={
                'rows': 4,
                'class': 'form-control',
                'placeholder': 'Расскажите о занятиях...'
            }),
            'rating': forms.RadioSelect(attrs={'class': 'form-check-input'}),
        }
        labels = {
            'rating': 'Оценка',
            'text': 'Текст отзыва',
        }