from django.contrib import admin
from django.urls import path,include
from myApp import views

urlpatterns = [
    path('index/',views.index,name='index'),
    path('welcome/',views.welcome,name='welcome'),
    path('lead/',views.lead,name='lead'),
    path('firstPage/',views.firstPage,name='firstPage'),
    path('secondPage/',views.secondPage,name='secondPage'),
    path('thirdPage/',views.thirdPage,name='thirdPage'),
    path('fourthPage/',views.fourthPage,name='fourthPage'),
    path('selfInfo/',views.selfInfo,name='selfInfo'),
    path('tableData/',views.tableData,name='tableData'),
    path('collectData/',views.collectData,name='collectData'),
    path('addHistory/<str:novelId>/',views.addHistory,name='addHistory'),
    path('delHistory/<str:novelId>/', views.delHistory, name='delHistory'),
    path('typeChart/', views.typeChart, name='typeChart'),
    path('InfoChart/', views.InfoChart, name='InfoChart'),
    path('wordCloud/', views.wordCloud, name='wordCloud'),
    path('bubbleChart/', views.bubbleChart, name='bubbleChart'),

    path('book/', views.book, name='book'),

    path('hotChart/', views.hotChart, name='hotChart'),
    path('visualization/', views.visualization, name='visualization'),
    path('book3d/', views.book3d, name='book3d'),
    path('radar/', views.radar, name='radar'),

    path('login/',views.login,name='login'),
    path('logOut/',views.logOut,name='logOut'),
    path('register/', views.register,name='register'),

    # 评论系统
    path('getComments/', views.getComments, name='getComments'),
    path('addComment/', views.addComment, name='addComment'),
    path('getBrowseHistory/', views.getBrowseHistory, name='getBrowseHistory'),
    
    # 个人中心 API
    path('updateProfile/', views.updateProfile, name='updateProfile'),
    path('changePassword/', views.changePassword, name='changePassword'),
    path('addCollection/', views.addCollection, name='addCollection'),
    path('delCollection/<str:novelId>/', views.delCollection, name='delCollection'),
    path('clearCollections/', views.clearCollections, name='clearCollections'),
    path('clearHistory/', views.clearHistory, name='clearHistory'),

    # 灵感工坊（第五页）
    path('fifthPage/', views.fifthPage, name='fifthPage'),
    path('saveUserProfile/', views.saveUserProfile, name='saveUserProfile'),

    # 作者详情页
    path('authorDetail/', views.authorDetail, name='authorDetail'),

    # AI 智能助手
    path('aiChat/', views.aiChat, name='aiChat'),
    path('getUserDataForAI/', views.getUserDataForAI, name='getUserDataForAI'),
]
