"""
Django settings for config project.
"""

import os
from pathlib import Path

# 优先使用 mysqlclient（MySQLdb）；未安装时再尝试 PyMySQL
try:
    import MySQLdb  # noqa: F401
except ImportError:
    try:
        import pymysql
        pymysql.install_as_MySQLdb()
    except ImportError:
        pass

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent # 注意：需要上溯三级

# Quick-start development settings - unsuitable for production
SECRET_KEY = 'django-insecure-z^2fd&yi-#(l)rucxe%4k!h5&t$4m2s8s_vfh1!d6849^pm_2b'
DEBUG = True
ALLOWED_HOSTS = ["*"]

# Application definition
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'myApp'
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.middleware.gzip.GZipMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    #'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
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
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME':'novelData',  # 在项目根目录创建数据库
        'USER':'root',
        'PASSWORD':'4321',
        'HOST':'localhost',
        'PORT':'3306',
        'CONN_MAX_AGE': 60,
    }
}

# 跨进程共享 firstPage 昂贵计算结果（词云/趋势/分类图）；多 worker 下优于仅进程内全局变量
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.filebased.FileBasedCache',
        'LOCATION': str(BASE_DIR / '.django_cache'),
        'OPTIONS': {'MAX_ENTRIES': 20000},
        'TIMEOUT': 86400 * 7,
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
LANGUAGE_CODE = 'zh-hans'
TIME_ZONE = 'Asia/Shanghai'
USE_I18N = True
USE_TZ = True

# Static files
STATIC_URL = '/static/'
STATICFILES_DIRS = (
    os.path.join(BASE_DIR, 'static'),
    os.path.join(BASE_DIR, 'myApp/static'),
)

# 导航中心 lead 页：是否启用全屏循环视频壁纸。默认 False（仅 PNG 静态底图），公网更省流量、避免大视频加载。
# 本地想保留动态背景时可在环境变量中设置：LEAD_USE_VIDEO_WALLPAPER=1
_LEAD_VID = os.environ.get('LEAD_USE_VIDEO_WALLPAPER', '').strip().lower()
LEAD_USE_VIDEO_WALLPAPER = _LEAD_VID in ('1', 'true', 'yes', 'on')

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
