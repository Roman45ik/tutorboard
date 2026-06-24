from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse
from multiselectfield import MultiSelectField


class Subject(models.Model):
    """Предметы для преподавания"""
    name = models.CharField(max_length=50, unique=True, verbose_name="Название предмета")
    icon = models.CharField(max_length=50, blank=True, verbose_name="Иконка")

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']
        verbose_name = "Предмет"
        verbose_name_plural = "Предметы"


class TutorProfile(models.Model):
    """Профиль репетитора"""

    EDUCATION_CHOICES = [
        ('bachelor', 'Бакалавр'),
        ('master', 'Магистр'),
        ('phd', 'Кандидат наук'),
        ('professor', 'Профессор'),
    ]

    FORMAT_CHOICES = [
        ('online', 'Онлайн'),
        ('offline', 'Очно'),
        ('both', 'Оба варианта'),
    ]

    PLATFORM_CHOICES = [
        ('zoom', 'Zoom'),
        ('skype', 'Skype'),
        ('teams', 'Microsoft Teams'),
        ('discord', 'Discord'),
        ('whatsapp', 'WhatsApp'),
        ('telegram', 'Telegram'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='tutor_profile',
        verbose_name="Пользователь"
    )

    title = models.CharField(max_length=200, verbose_name="Заголовок объявления")
    photo = models.ImageField(
        upload_to='tutors/photos/',
        blank=True,
        null=True,
        verbose_name="Фото"
    )
    about = models.TextField(verbose_name="О преподавателе", help_text="Расскажите о себе")

    education = models.CharField(
        max_length=20,
        choices=EDUCATION_CHOICES,
        default='bachelor',
        verbose_name="Образование"
    )
    experience_years = models.PositiveIntegerField(
        default=0,
        verbose_name="Лет опыта"
    )
    experience_description = models.TextField(
        blank=True,
        verbose_name="Описание опыта"
    )

    subjects = models.ManyToManyField(
        Subject,
        related_name='tutors',
        verbose_name="Предметы"
    )

    teaching_format = models.CharField(
        max_length=10,
        choices=FORMAT_CHOICES,
        default='both',
        verbose_name="Формат занятий"
    )
    platforms = MultiSelectField(
        choices=PLATFORM_CHOICES,
        blank=True,
        verbose_name="Платформы для занятий"
    )

    price_per_hour = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Цена за час (₽)"
    )

    phone = models.CharField(max_length=20, blank=True, verbose_name="Телефон")
    email = models.EmailField(blank=True, verbose_name="Email")
    telegram = models.CharField(
        max_length=100,
        blank=True,
        help_text="@username",
        verbose_name="Telegram"
    )

    is_active = models.BooleanField(default=True, verbose_name="Активен")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Создан")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Обновлен")

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.title}"

    def get_absolute_url(self):
        return reverse('tutors:detail', kwargs={'pk': self.pk})

    def average_rating(self):
        """Средний рейтинг из отзывов"""
        reviews = self.reviews.all()
        if reviews:
            return round(sum(r.rating for r in reviews) / len(reviews), 1)
        return 0

    def reviews_count(self):
        return self.reviews.count()

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Профиль репетитора"
        verbose_name_plural = "Профили репетиторов"


class Review(models.Model):
    """Отзывы о репетиторе"""

    RATING_CHOICES = [(i, str(i)) for i in range(1, 6)]

    tutor = models.ForeignKey(
        TutorProfile,
        on_delete=models.CASCADE,
        related_name='reviews',
        verbose_name="Репетитор"
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='written_reviews',
        verbose_name="Автор"
    )
    text = models.TextField(verbose_name="Текст отзыва")
    rating = models.IntegerField(
        choices=RATING_CHOICES,
        verbose_name="Оценка"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Создан")
    is_verified = models.BooleanField(default=False, verbose_name="Подтвержден")

    def __str__(self):
        return f"Отзыв от {self.author.username} о {self.tutor.user.username} - {self.rating}⭐"

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Отзыв"
        verbose_name_plural = "Отзывы"