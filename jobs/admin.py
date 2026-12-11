from django.contrib import admin

from .models import Job, JobMatch


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ('title', 'company', 'location', 'work_mode', 'employment_type', 'is_sample', 'is_active', 'created_at')
    list_filter = ('work_mode', 'employment_type', 'category', 'is_sample', 'is_active')
    search_fields = ('title', 'company', 'location', 'description')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(JobMatch)
class JobMatchAdmin(admin.ModelAdmin):
    list_display = ('user', 'resume', 'job', 'match_score', 'updated_at')
    list_filter = ('match_score', 'updated_at')
    search_fields = ('user__username', 'resume__title', 'job__title', 'job__company')
    readonly_fields = ('created_at', 'updated_at')
