"""
Django settings for config project.
Ders Programı Yönetim Sistemi
"""

from pathlib import Path
import os

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent


# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = 'django-insecure-degistir-bunu-production-da'  # Production'da değiştirin!

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

ALLOWED_HOSTS = []


# Application definition
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    # Third party apps
    'rest_framework',  # ✅ YENİ: Django REST Framework
    'crispy_forms',  # Form düzenlemesi için
    'crispy_bootstrap5',  # Bootstrap 5 desteği
    'django_filters',  # Filtreleme için
    'smart_selects',  # İlişkili dropdown'lar için
    
    # Local apps
    'apps.accounts',  # Kullanıcı yönetimi
    'apps.academic',  # Akademik yapı (kampüs, birim, program)
    'apps.resources',  # Kaynaklar (derslik, öğretim elemanı)
    'apps.courses',  # Dersler ve şubeler
    'apps.schedule',  # Ders programı (ana modül)
    'apps.reports',  # Raporlama
    'apps.dashboard',  # Kontrol paneli
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],  # Global templates klasörü
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'


# Database
# SQLite kullanıyoruz (geliştirme için)
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}


# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# Internationalization
LANGUAGE_CODE = 'tr-tr'  # Türkçe

TIME_ZONE = 'Europe/Istanbul'  # İstanbul saat dilimi

USE_I18N = True

USE_TZ = True


# Static files (CSS, JavaScript, Images)
STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'  # Toplanan static dosyalar
STATICFILES_DIRS = [
    BASE_DIR / 'static',  # Geliştirme sırasında static dosyalar
]

# Media files (Kullanıcı yüklemeleri)
MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'


# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# Custom User Model (ileride oluşturacağız)
AUTH_USER_MODEL = 'accounts.CustomUser'  # Özel kullanıcı modeli


# Crispy Forms (Bootstrap 5)
CRISPY_ALLOWED_TEMPLATE_PACKS = "bootstrap5"
CRISPY_TEMPLATE_PACK = "bootstrap5"


# Login/Logout URLs
LOGIN_URL = 'accounts:login'  # Giriş sayfası
LOGIN_REDIRECT_URL = 'accounts:dashboard'  # Giriş sonrası yönlendirme
LOGOUT_REDIRECT_URL = 'accounts:login'  # Çıkış sonrası yönlendirme


# Email settings (Geliştirme için - console'da göster)
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
# Production'da gerçek email ayarları:
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'hakanturk48@gmail.com'
EMAIL_HOST_PASSWORD = 'odpwkbdytpsvtuor'
DEFAULT_FROM_EMAIL = 'Ders Programı <hakanturk48@gmail.com>'


# Mesaj framework için Bootstrap sınıfları
from django.contrib.messages import constants as messages
MESSAGE_TAGS = {
    messages.DEBUG: 'alert-secondary',
    messages.INFO: 'alert-info',
    messages.SUCCESS: 'alert-success',
    messages.WARNING: 'alert-warning',
    messages.ERROR: 'alert-danger',
}


# Session ayarları
SESSION_COOKIE_AGE = 86400  # 24 saat (saniye cinsinden)
SESSION_SAVE_EVERY_REQUEST = True  # Her istekte session'ı güncelle

# Smart Selects için jQuery URL (Django admin'deki jQuery'yi kullan)
USE_DJANGO_JQUERY = True


# ✅ YENİ: Django REST Framework ayarları
REST_FRAMEWORK = {
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.SessionAuthentication',
    ],
    'DEFAULT_RENDERER_CLASSES': [
        'rest_framework.renderers.JSONRenderer',
    ],
}