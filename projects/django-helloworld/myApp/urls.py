from django.contrib import admin
from django.urls import path,include
from myApp import views

urlpatterns = [
    path('index/',views.index,name='index'),
    path('welcome/',views.welcome,name='welcome'),
    path('welcome/platform-intro/', views.platformIntro, name='platformIntro'),
    path('welcome/library-intro/', views.libraryIntro, name='libraryIntro'),
    path('welcome/analysis-intro/', views.analysisIntro, name='analysisIntro'),
    path('welcome/about-intro/', views.aboutIntro, name='aboutIntro'),
    path('welcome/feature/data-analysis/', views.featureDataAnalysis, name='featureDataAnalysis'),
    path('welcome/feature/reading-gene/', views.featureReadingGene, name='featureReadingGene'),
    path('welcome/feature/book3d/', views.featureBook3D, name='featureBook3D'),
    path('welcome/feature/history/', views.featureHistory, name='featureHistory'),
    path('lead/',views.lead,name='lead'),
    path('community/', views.community_page, name='community_page'),
    path('community/api/posts/', views.community_api_posts, name='community_api_posts'),
    path('community/api/post/', views.community_api_post_create, name='community_api_post_create'),
    path('community/api/repost/', views.community_api_repost, name='community_api_repost'),
    path('community/api/comments/', views.community_api_comments, name='community_api_comments'),
    path('community/api/comment/', views.community_api_comment_create, name='community_api_comment_create'),
    path('community/api/post-like/', views.community_api_post_like, name='community_api_post_like'),
    path('community/api/comment-like/', views.community_api_comment_like, name='community_api_comment_like'),
    path('community/analytics/', views.community_analytics_page, name='community_analytics'),
    path('community/api/analytics/', views.community_api_analytics, name='community_api_analytics'),
    path('community/upload-image/', views.upload_community_image, name='upload_community_image'),
    path('community/api/bookmark/', views.community_api_bookmark, name='community_api_bookmark'),
    path('community/api/view/', views.community_api_record_view, name='community_api_record_view'),
    path('community/api/follow/', views.community_api_follow, name='community_api_follow'),
    path('community/api/follow-list/', views.community_api_follow_list, name='community_api_follow_list'),
    path('community/api/follow-status/', views.community_api_follow_status, name='community_api_follow_status'),
    path('community/api/users/', views.community_api_users_search, name='community_api_users_search'),
    path('community/api/leaderboard/', views.community_api_leaderboard, name='community_api_leaderboard'),
    path('community/api/messages/', views.community_api_messages_inbox, name='community_api_messages_inbox'),
    path('community/api/messages/thread/', views.community_api_messages_thread, name='community_api_messages_thread'),
    path('community/api/messages/send/', views.community_api_messages_send, name='community_api_messages_send'),
    path('firstPage/', views.first_page_legacy_redirect, name='firstPage'),
    path('firstPage/structure/', views.first_page_structure, name='first_page_structure'),
    path('firstPage/semantic/', views.first_page_semantic, name='first_page_semantic'),
    path('firstPage/reader-geo/', views.reader_geo_page, name='reader_geo_page'),
    path('secondPage/',views.secondPage,name='secondPage'),
    path('secondPage/classic-excerpts/', views.classic_excerpts, name='classic_excerpts'),
    path('secondPage/classic-excerpts/add/', views.classic_excerpts_add, name='classic_excerpts_add'),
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
    path('leavePage/', views.leavePage, name='leavePage'),
    path('register/', views.register,name='register'),

    # 评论系统
    path('getComments/', views.getComments, name='getComments'),
    path('addComment/', views.addComment, name='addComment'),
    path('getBrowseHistory/', views.getBrowseHistory, name='getBrowseHistory'),
    path('getCollections/', views.getCollections, name='getCollections'),
    
    # 个人中心 API
    path('updateProfile/', views.updateProfile, name='updateProfile'),
    path('changePassword/', views.changePassword, name='changePassword'),
    path('submitFeedback/', views.submitUserFeedback, name='submitFeedback'),
    path('uploadAvatar/', views.uploadAvatar, name='uploadAvatar'),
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
    path('aiLlmValidate/', views.aiLlmValidate, name='aiLlmValidate'),
    path('getUserDataForAI/', views.getUserDataForAI, name='getUserDataForAI'),
]
