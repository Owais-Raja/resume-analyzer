from django.contrib import admin

from .models import JobApplication


@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    list_display = ('job_title', 'company', 'user', 'status', 'applied_date', 'interview_date', 'updated_at')
    list_filter = ('status', 'applied_date', 'updated_at')
    search_fields = ('job_title', 'company', 'user__username', 'notes')
    readonly_fields = ('created_at', 'updated_at')
