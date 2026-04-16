from django.conf import settings
from django.contrib import admin
from django.urls import path, include
from django.contrib.staticfiles.urls import staticfiles_urlpatterns
import myApp.views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('favicon.ico', myApp.views.favicon_view),
    path('', myApp.views.welcome, name='welcome'),  # 根路径指向欢迎页
    path('myApp/', include('myApp.urls')),
]

# runserver 会自动挂静态；Gunicorn 不会，开发模式下需显式加入，否则 /static/js/*.js 404（词云等白屏）
if settings.DEBUG:
    urlpatterns += staticfiles_urlpatterns()
