from .settings import *

DEBUG = False

ALLOWED_HOSTS = ['*']  # В продакшене замени на свой домен

# Статика для продакшена
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATIC_URL = '/static/'

# Настройки базы данных (для PythonAnywhere)
import os
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'your_db_name',
        'USER': 'your_username',
        'PASSWORD': 'your_password',
        'HOST': 'your_db_host',
    }
}

# Безопасность
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True