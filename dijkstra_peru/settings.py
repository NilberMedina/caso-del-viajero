from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
SECRET_KEY = 'django-insecure-dijkstra-peru-2024'
DEBUG = True
ALLOWED_HOSTS = ['*']

INSTALLED_APPS = [
    'django.contrib.staticfiles',
    'dijkstra_app',
]

TEMPLATES = [{
    'BACKEND': 'django.template.backends.django.DjangoTemplates',
    'DIRS': [],
    'APP_DIRS': True,
    'OPTIONS': {'context_processors': [
        'django.template.context_processors.request',
    ]},
}]

STATIC_URL = '/static/'
ROOT_URLCONF = 'dijkstra_peru.urls'

# ⚠️ REEMPLAZA CON TU API KEY DE GOOGLE MAPS
GOOGLE_MAPS_API_KEY = 'AIzaSyDPlam8h5eWqUbJnAU1SZJFBKdbxs1WDgI'
