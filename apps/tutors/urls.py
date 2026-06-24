from django.urls import path
from . import views

app_name = 'tutors'

urlpatterns = [
    path('', views.tutor_list, name='list'),
    path('tutor/<int:pk>/', views.tutor_detail, name='detail'),
    path('create/', views.tutor_create, name='create'),
    path('edit/', views.tutor_edit, name='edit'),
]