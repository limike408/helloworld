from django.contrib import admin
from django.urls import path,include
import myApp.views
urlpatterns = [
    path('admin/', admin.site.urls),
    path('',myApp.views.welcome,name='welcome'),  # 根路径指向欢迎页
    path('myApp/',include("myApp.urls", namespace='myApp'))
]
