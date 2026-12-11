from django.contrib import admin

from .models import Resume


@admin.register(Resume)
class ResumeAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'file_type', 'version', 'is_scanned', 'uploaded_at')
    list_filter = ('file_type', 'is_scanned', 'uploaded_at')
    search_fields = ('title', 'original_filename', 'user__username', 'user__email')
    readonly_fields = ('uploaded_at', 'updated_at', 'file_size')
