from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Value, CharField
from django.db.models.functions import Concat
from django.http import HttpResponse
from .models import TutorProfile, Subject, Review
from .forms import TutorProfileForm, ReviewForm
from django.db.models import Q, Avg

def tutor_list(request):
    """Список всех репетиторов с умным поиском и фильтрацией"""
    tutors = TutorProfile.objects.filter(is_active=True)

    # Умный поиск
    search_query = request.GET.get('q')
    if search_query:
        # Разбиваем запрос на слова
        search_words = search_query.split()

        # Создаем сложный поисковый запрос
        search_filter = Q()

        for word in search_words:
            search_filter |= (
                    Q(title__icontains=word) |
                    Q(about__icontains=word) |
                    Q(user__first_name__icontains=word) |
                    Q(user__last_name__icontains=word) |
                    Q(user__username__icontains=word) |
                    Q(subjects__name__icontains=word) |
                    Q(experience_description__icontains=word)
            )

        # Поиск по точному совпадению фразы
        exact_match = Q(
            title__icontains=search_query
        ) | Q(
            about__icontains=search_query
        )

        # Объединяем поиски (точные совпадения имеют приоритет)
        tutors = tutors.filter(search_filter | exact_match).distinct()

        # Сортировка по релевантности (сначала точные совпадения)
        tutors = tutors.annotate(
            exact_title_match=Q(title__icontains=search_query),
            exact_about_match=Q(about__icontains=search_query)
        ).order_by('-exact_title_match', '-exact_about_match', '-created_at')

    # Фильтр по предметам
    subject_id = request.GET.get('subject')
    if subject_id:
        tutors = tutors.filter(subjects__id=subject_id)

    # Фильтр по формату
    format_filter = request.GET.get('format')
    if format_filter:
        if format_filter == 'online':
            tutors = tutors.filter(Q(teaching_format='online') | Q(teaching_format='both'))
        elif format_filter == 'offline':
            tutors = tutors.filter(Q(teaching_format='offline') | Q(teaching_format='both'))

    # Фильтр по цене
    price_min = request.GET.get('price_min')
    price_max = request.GET.get('price_max')
    if price_min:
        tutors = tutors.filter(price_per_hour__gte=price_min)
    if price_max:
        tutors = tutors.filter(price_per_hour__lte=price_max)

    # Сортировка
    sort_by = request.GET.get('sort')
    if sort_by == 'price_low':
        tutors = tutors.order_by('price_per_hour')
    elif sort_by == 'price_high':
        tutors = tutors.order_by('-price_per_hour')
    elif sort_by == 'rating':
        # Сортировка по рейтингу (требуется аннотация)
        tutors = tutors.annotate(
            avg_rating=Avg('reviews__rating')
        ).order_by('-avg_rating', '-created_at')
    else:  # по умолчанию - новые
        tutors = tutors.order_by('-created_at')

    # Пагинация
    paginator = Paginator(tutors, 9)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    subjects = Subject.objects.all()

    context = {
        'page_obj': page_obj,
        'subjects': subjects,
        'search_query': search_query,
    }
    return render(request, 'tutors/list.html', context)
def tutor_detail(request, pk):
    """Страница репетитора с отзывами"""
    tutor = get_object_or_404(TutorProfile, pk=pk, is_active=True)
    reviews = tutor.reviews.filter(is_verified=True)

    # Форма для отзыва
    if request.method == 'POST' and request.user.is_authenticated:
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.tutor = tutor
            review.author = request.user
            review.save()
            messages.success(request, 'Ваш отзыв добавлен и будет опубликован после проверки!')
            return redirect('tutors:detail', pk=tutor.pk)
    else:
        form = ReviewForm()

    context = {
        'tutor': tutor,
        'reviews': reviews,
        'form': form,
        'average_rating': tutor.average_rating(),
    }
    return render(request, 'tutors/detail.html', context)


@login_required
def tutor_create(request):
    """Создание профиля репетитора"""
    # Проверка: есть ли уже профиль
    if hasattr(request.user, 'tutor_profile'):
        messages.warning(request, 'У вас уже есть профиль репетитора')
        return redirect('tutors:detail', pk=request.user.tutor_profile.pk)

    if request.method == 'POST':
        form = TutorProfileForm(request.POST, request.FILES)
        if form.is_valid():
            tutor_profile = form.save(commit=False)
            tutor_profile.user = request.user
            tutor_profile.save()
            form.save_m2m()  # Сохраняем ManyToMany
            messages.success(request, 'Профиль репетитора успешно создан!')
            return redirect('tutors:detail', pk=tutor_profile.pk)
    else:
        form = TutorProfileForm()

    return render(request, 'tutors/edit.html', {'form': form, 'is_new': True})


@login_required
def tutor_edit(request):
    """Редактирование профиля репетитора"""
    tutor = get_object_or_404(TutorProfile, user=request.user)

    if request.method == 'POST':
        form = TutorProfileForm(request.POST, request.FILES, instance=tutor)
        if form.is_valid():
            form.save()
            messages.success(request, 'Профиль успешно обновлен!')
            return redirect('tutors:detail', pk=tutor.pk)
    else:
        form = TutorProfileForm(instance=tutor)

    return render(request, 'tutors/edit.html', {'form': form, 'is_new': False})