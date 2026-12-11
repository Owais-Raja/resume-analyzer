from django.contrib.auth.models import User
from django.db import models

from jobs.models import Job
from resumes.models import Resume


class JobApplication(models.Model):
    """User-tracked job application and status progression."""

    STATUS_SAVED = 'Saved'
    STATUS_APPLIED = 'Applied'
    STATUS_UNDER_REVIEW = 'Under Review'
    STATUS_INTERVIEW = 'Interview Scheduled'
    STATUS_REJECTED = 'Rejected'
    STATUS_SELECTED = 'Selected'

    STATUS_CHOICES = [
        (STATUS_SAVED, 'Saved'),
        (STATUS_APPLIED, 'Applied'),
        (STATUS_UNDER_REVIEW, 'Under Review'),
        (STATUS_INTERVIEW, 'Interview Scheduled'),
        (STATUS_REJECTED, 'Rejected'),
        (STATUS_SELECTED, 'Selected'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='applications',
    )
    job = models.ForeignKey(
        Job,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='applications',
    )
    job_title = models.CharField(max_length=200)
    company = models.CharField(max_length=150)
    location = models.CharField(max_length=150, blank=True)
    resume = models.ForeignKey(
        Resume,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='applications',
    )
    status = models.CharField(
        max_length=30,
        choices=STATUS_CHOICES,
        default=STATUS_SAVED,
        db_index=True,
    )
    applied_date = models.DateField(null=True, blank=True)
    interview_date = models.DateTimeField(null=True, blank=True)
    application_url = models.URLField(max_length=500, blank=True)
    notes = models.TextField(blank=True)
    status_history = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at', '-created_at']
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['user', '-updated_at']),
        ]
        verbose_name = 'Job Application'
        verbose_name_plural = 'Job Applications'

    def __str__(self):
        return f'{self.job_title} at {self.company} [{self.status}]'
