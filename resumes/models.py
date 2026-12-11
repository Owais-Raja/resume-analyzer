import os
import uuid
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import models


def resume_upload_path(instance, filename):
    """Store uploaded resumes in user-scoped directories under MEDIA_ROOT/resumes/."""
    ext = os.path.splitext(filename)[1].lower()
    safe_name = f'{uuid.uuid4().hex}{ext}'
    user_id = instance.user_id or 'anonymous'
    return f'resumes/user_{user_id}/{safe_name}'


def validate_resume_file_extension(value):
    ext = os.path.splitext(value.name)[1].lower()
    if ext not in ('.pdf', '.docx'):
        raise ValidationError('Only PDF and DOCX files are supported.')


class Resume(models.Model):
    """Uploaded resume document and its extracted/parsed structured content."""

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='resumes',
    )
    title = models.CharField(max_length=200)
    original_filename = models.CharField(max_length=255, blank=True)
    file = models.FileField(
        upload_to=resume_upload_path,
        validators=[validate_resume_file_extension],
    )
    file_type = models.CharField(max_length=10, blank=True)
    file_size = models.PositiveIntegerField(default=0)
    extracted_text = models.TextField(blank=True)
    parsed_data = models.JSONField(default=dict, blank=True)
    version = models.PositiveIntegerField(default=1)
    is_scanned = models.BooleanField(default=False)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-uploaded_at']
        indexes = [
            models.Index(fields=['user', '-uploaded_at']),
        ]
        verbose_name = 'Resume'
        verbose_name_plural = 'Resumes'

    def __str__(self):
        return f'{self.title} (v{self.version})'

    @property
    def file_size_kb(self):
        if not self.file_size:
            return '0 KB'
        if self.file_size >= 1024 * 1024:
            return f'{self.file_size / (1024 * 1024):.2f} MB'
        return f'{max(1, round(self.file_size / 1024))} KB'

    @property
    def latest_analysis(self):
        return self.analyses.order_by('-created_at').first()

    @property
    def extracted_skills(self):
        return self.parsed_data.get('skills', []) if isinstance(self.parsed_data, dict) else []
