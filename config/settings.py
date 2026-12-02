"""
Django settings for urban_infrastructure project.
"""

import os
import sys
from pathlib import Path

import dj_database_url
from django.core.exceptions import ImproperlyConfigured

try:
    from dotenv import load_dotenv
except ImportError:
    def load_dotenv(path):
        """Lecture minimale de .env si python-dotenv n'est pas encore installé."""
        if not Path(path).exists():
            return
        for line in Path(path).read_text(encoding='utf-8').splitlines():
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))

# Build paths
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / '.env')


def env_bool(name, default=False):
    return os.getenv(name, str(default)).lower() in {'1', 'true', 'yes', 'on'}


def env_clean(name, default=''):
    """Valeur sans espaces ni guillemets parasites (copiés depuis un fichier .env)."""
    return os.getenv(name, default).strip().strip('"\'').strip()


def env_list(name, default=''):
    return [value.strip() for value in os.getenv(name, default).split(',') if value.strip()]


# SECURITY WARNING: keep the secret key used in production secret!
DEBUG = env_bool('DEBUG', False)
SECRET_KEY = os.getenv('SECRET_KEY', '')
if not SECRET_KEY:
    if not DEBUG:
        raise ImproperlyConfigured('SECRET_KEY must be set when DEBUG is False.')
    SECRET_KEY = 'django-insecure-local-development-only'
elif not DEBUG and (
    SECRET_KEY.startswith('django-insecure-')
    or SECRET_KEY == 'your-secret-key-change-in-production'
):
    raise ImproperlyConfigured('Replace the development SECRET_KEY before production.')

# SECURITY WARNING: don't run with debug turned on in production!
ALLOWED_HOSTS = env_list('ALLOWED_HOSTS', 'localhost,127.0.0.1,testserver')

# Hôtes publics autorisés pour les photos envoyées par les intégrations du chatbot.
# Vide = tout hôte dont l'adresse résolue est publique.
CHATBOT_PHOTO_HOSTS = env_list('CHATBOT_PHOTO_HOSTS', '')

# Sur le site hébergé, l'accueil ne montre que le signalement et le suivi citoyens.
CITIZEN_HOME_ONLY = env_bool('CITIZEN_HOME_ONLY', not DEBUG)

# Application definition
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    # Third-party apps
    'rest_framework',
    'corsheaders',
    'rest_framework.authtoken',
    
    # Local apps
    'urban_infrastructure.users',
    'urban_infrastructure.incidents',
    'urban_infrastructure.assets',
    'urban_infrastructure.interventions',
    'urban_infrastructure.reports',
    'urban_infrastructure.notifications.apps.NotificationsConfig',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'corsheaders.middleware.CorsMiddleware',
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
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'config.context_processors.chatbot',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'

# Database
DB_ENGINE = os.getenv('DB_ENGINE', 'django.db.backends.sqlite3')
DATABASE_URL = os.getenv('DATABASE_URL')
if DATABASE_URL:
    DATABASES = {
        'default': dj_database_url.config(
            default=DATABASE_URL,
            conn_max_age=600,
            conn_health_checks=True,
            ssl_require=not DEBUG,
        ),
    }
else:
    DATABASES = {'default': {'ENGINE': DB_ENGINE}}
    if DB_ENGINE == 'django.db.backends.sqlite3':
        DATABASES['default']['NAME'] = os.getenv('DB_NAME', str(BASE_DIR / 'db.sqlite3'))
    elif DB_ENGINE == 'django.db.backends.postgresql':
        DATABASES['default'].update({
            'NAME': os.getenv('DB_NAME', 'giu'),
            'USER': os.getenv('DB_USER', 'postgres'),
            'PASSWORD': os.getenv('DB_PASSWORD', ''),
            'HOST': os.getenv('DB_HOST', 'localhost'),
            'PORT': os.getenv('DB_PORT', '5432'),
        })
    else:
        raise ImproperlyConfigured(f'Unsupported database engine: {DB_ENGINE}')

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

# Accélère fortement la suite de tests (le hachage PBKDF2 domine sinon le temps d'exécution).
if len(sys.argv) > 1 and sys.argv[1] == 'test':
    PASSWORD_HASHERS = ['django.contrib.auth.hashers.MD5PasswordHasher']

# Internationalization
LANGUAGE_CODE = 'fr-fr'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

# Static files (CSS, JavaScript, Images)
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [BASE_DIR / 'static']

# Media files
MEDIA_URL = '/media/'
MEDIA_ROOT = Path(os.getenv('MEDIA_ROOT', str(BASE_DIR / 'media')))
SERVE_MEDIA = env_bool('SERVE_MEDIA', False)
# Le disque de Render gratuit est effacé à chaque redémarrage : avec MEDIA_S3_ENDPOINT_URL
# (Neon Object Storage ou tout service compatible S3), les photos sont stockées dans
# un bucket privé et affichées par des liens signés temporaires.
MEDIA_S3_ENDPOINT_URL = env_clean('MEDIA_S3_ENDPOINT_URL')
# Affiche les comptes de démonstration sur la page de connexion (jamais par défaut en production).
SHOW_DEMO_ACCOUNTS = env_bool('SHOW_DEMO_ACCOUNTS', DEBUG)

# Email notifications
# Avec une clé Brevo, les e-mails passent par son API HTTPS (le SMTP est bloqué sur Render gratuit).
BREVO_API_KEY = os.getenv('BREVO_API_KEY', '')
if BREVO_API_KEY:
    _default_email_backend = 'urban_infrastructure.notifications.email_backends.BrevoEmailBackend'
elif DEBUG:
    _default_email_backend = 'django.core.mail.backends.console.EmailBackend'
else:
    _default_email_backend = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_BACKEND = os.getenv('EMAIL_BACKEND', _default_email_backend)
EMAIL_HOST = os.getenv('EMAIL_HOST', '')
EMAIL_PORT = int(os.getenv('EMAIL_PORT', '587'))
EMAIL_HOST_USER = os.getenv('EMAIL_HOST_USER', '')
EMAIL_HOST_PASSWORD = os.getenv('EMAIL_HOST_PASSWORD', '')
EMAIL_USE_TLS = env_bool('EMAIL_USE_TLS', True)
EMAIL_USE_SSL = env_bool('EMAIL_USE_SSL', False)
DEFAULT_FROM_EMAIL = os.getenv('DEFAULT_FROM_EMAIL', 'notifications@localhost')

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Custom User Model
AUTH_USER_MODEL = 'users.CustomUser'

# REST Framework Configuration
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.TokenAuthentication',
        'rest_framework.authentication.SessionAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_PAGINATION_CLASS': 'urban_infrastructure.pagination.StandardPagination',
    'PAGE_SIZE': 50,
    'DEFAULT_THROTTLE_RATES': {
        'anon': '20/hour',
        'login': os.getenv('LOGIN_THROTTLE_RATE', '20/minute'),
        'chatbot': os.getenv('CHATBOT_THROTTLE_RATE', '300/hour'),
    },
    'DEFAULT_FILTER_BACKENDS': [
        'rest_framework.filters.SearchFilter',
        'rest_framework.filters.OrderingFilter',
    ],
}

# Chatbot (Typebot auto-hébergé ou n8n) : clé envoyée dans l'en-tête X-Chatbot-Key pour obtenir
# un quota dédié, et bulle de discussion Typebot affichée sur les pages publiques.
CHATBOT_API_KEY = os.getenv('CHATBOT_API_KEY', '')
TYPEBOT_ID = os.getenv('TYPEBOT_ID', '')
TYPEBOT_API_HOST = os.getenv('TYPEBOT_API_HOST', '')

# CORS Configuration
CORS_ALLOWED_ORIGINS = env_list(
    'CORS_ALLOWED_ORIGINS',
    'http://localhost:3000,http://localhost:8000,http://127.0.0.1:3000,http://127.0.0.1:8000',
)

# Paramètres à activer via les variables d'environnement en production.
SECURE_SSL_REDIRECT = env_bool('SECURE_SSL_REDIRECT', not DEBUG)
SESSION_COOKIE_SECURE = env_bool('SESSION_COOKIE_SECURE', not DEBUG)
CSRF_COOKIE_SECURE = env_bool('CSRF_COOKIE_SECURE', not DEBUG)
CSRF_TRUSTED_ORIGINS = env_list('CSRF_TRUSTED_ORIGINS')
SECURE_HSTS_SECONDS = int(
    os.getenv('SECURE_HSTS_SECONDS', '0' if DEBUG else '31536000')
)
SECURE_HSTS_INCLUDE_SUBDOMAINS = env_bool('SECURE_HSTS_INCLUDE_SUBDOMAINS', False)
SECURE_HSTS_PRELOAD = env_bool('SECURE_HSTS_PRELOAD', False)
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = 'DENY'

if not DEBUG:
    STORAGES = {
        # Sans « default », Django ne peut pas enregistrer les photos envoyées.
        'default': {
            'BACKEND': 'django.core.files.storage.FileSystemStorage',
        },
        'staticfiles': {
            'BACKEND': 'whitenoise.storage.CompressedManifestStaticFilesStorage',
        },
    }
    if MEDIA_S3_ENDPOINT_URL:
        from botocore.config import Config as BotoConfig

        STORAGES['default'] = {
            'BACKEND': 'storages.backends.s3.S3Storage',
            'OPTIONS': {
                'endpoint_url': MEDIA_S3_ENDPOINT_URL,
                'region_name': env_clean('MEDIA_S3_REGION'),
                'access_key': env_clean('MEDIA_S3_ACCESS_KEY_ID'),
                'secret_key': env_clean('MEDIA_S3_SECRET_ACCESS_KEY'),
                'bucket_name': env_clean('MEDIA_S3_BUCKET', 'photos'),
                # Liens signés valables 24 h, recalculés à chaque réponse de l'API.
                'querystring_auth': True,
                'querystring_expire': 24 * 3600,
                'file_overwrite': False,
                # Les sommes de contrôle ajoutées par défaut depuis boto3 1.36
                # ne sont pas acceptées par tous les services compatibles S3.
                'client_config': BotoConfig(
                    signature_version='s3v4',
                    s3={'addressing_style': 'path'},
                    request_checksum_calculation='when_required',
                    response_checksum_validation='when_required',
                ),
            },
        }
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')

# Affiche les erreurs (traces comprises) dans la console, donc dans les logs de Render :
# sans DEBUG, Django ne les envoie par défaut qu'aux ADMINS par e-mail.
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'console': {'class': 'logging.StreamHandler'},
    },
    'root': {
        'handlers': ['console'],
        'level': 'WARNING',
    },
    'loggers': {
        'django.request': {'handlers': ['console'], 'level': 'ERROR', 'propagate': False},
    },
}
