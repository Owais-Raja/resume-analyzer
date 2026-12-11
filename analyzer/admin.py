from django.contrib import admin

from .models import ResumeAnalysis


@admin.register(ResumeAnalysis)
class ResumeAnalysisAdmin(admin.ModelAdmin):
    list_display = ('resume', 'user', 'target_role', 'ats_score', 'analysis_mode', 'created_at')
    list_filter = ('target_role', 'analysis_mode', 'created_at')
    search_fields = ('resume__title', 'user__username', 'target_role', 'summary')
    readonly_fields = ('created_at',)
