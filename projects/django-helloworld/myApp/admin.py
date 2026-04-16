from django.contrib import admin
from myApp.models import UserFeedbackSurvey


@admin.register(UserFeedbackSurvey)
class UserFeedbackSurveyAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username',)
    readonly_fields = ('user', 'answers', 'created_at')
