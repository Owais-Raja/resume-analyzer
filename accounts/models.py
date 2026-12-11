from django.contrib.auth.models import User
from django.db import models


class UserProfile(models.Model):
    """Extended profile and role information for each user."""

    ROLE_JOB_SEEKER = 'job_seeker'
    ROLE_ADMIN = 'admin'
    ROLE_CHOICES = [
        (ROLE_JOB_SEEKER, 'Job Seeker'),
        (ROLE_ADMIN, 'Administrator'),
    ]

    EXPERIENCE_CHOICES = [
        ('Entry Level (0-1 yrs)', 'Entry Level (0-1 yrs)'),
        ('Junior (1-3 yrs)', 'Junior (1-3 yrs)'),
        ('Mid-Level (3-5 yrs)', 'Mid-Level (3-5 yrs)'),
        ('Senior (5-8 yrs)', 'Senior (5-8 yrs)'),
        ('Lead / Principal (8+ yrs)', 'Lead / Principal (8+ yrs)'),
    ]

    WORK_MODE_CHOICES = [
        ('Any', 'Any'),
        ('Remote', 'Remote'),
        ('Hybrid', 'Hybrid'),
        ('Onsite', 'Onsite'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile',
    )
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default=ROLE_JOB_SEEKER,
        db_index=True,
    )
    full_name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=30, blank=True)
    profile_picture = models.ImageField(
        upload_to='profiles/',
        blank=True,
        null=True,
    )
    preferred_role = models.CharField(max_length=120, blank=True)
    preferred_location = models.CharField(max_length=120, blank=True)
    experience_level = models.CharField(
        max_length=50,
        choices=EXPERIENCE_CHOICES,
        blank=True,
    )
    work_mode_preference = models.CharField(
        max_length=20,
        choices=WORK_MODE_CHOICES,
        default='Any',
        blank=True,
    )
    expected_salary = models.CharField(max_length=80, blank=True)
    skills = models.TextField(
        blank=True,
        help_text='Comma-separated list of your key skills.',
    )
    education = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'User Profile'
        verbose_name_plural = 'User Profiles'

    def __str__(self):
        return f'{self.full_name or self.user.username} ({self.get_role_display()})'

    @property
    def is_admin_role(self):
        return self.user.is_superuser or self.user.is_staff or self.role == self.ROLE_ADMIN

    @property
    def skills_list(self):
        if not self.skills:
            return []
        return [s.strip() for s in self.skills.split(',') if s.strip()]
