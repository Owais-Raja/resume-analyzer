from django.contrib import admin

from .models import UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'user', 'email', 'role', 'preferred_role', 'experience_level', 'created_at')
    list_filter = ('role', 'experience_level', 'work_mode_preference')
    search_fields = ('full_name', 'email', 'user__username', 'preferred_role', 'skills')
    readonly_fields = ('created_at', 'updated_at')
