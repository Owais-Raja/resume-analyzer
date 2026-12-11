from django.contrib.auth.models import User
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from resumes.models import Resume


class Job(models.Model):
    """Job listing (admin-managed or seeded sample opportunity)."""

    WORK_MODE_CHOICES = [
        ('Remote', 'Remote'),
        ('Hybrid', 'Hybrid'),
        ('Onsite', 'Onsite'),
    ]

    EMPLOYMENT_TYPE_CHOICES = [
        ('Full-time', 'Full-time'),
        ('Part-time', 'Part-time'),
        ('Internship', 'Internship'),
        ('Contract', 'Contract'),
    ]

    CATEGORY_CHOICES = [
        ('Software Engineering', 'Software Engineering'),
        ('Web Development', 'Web Development'),
        ('Data & Analytics', 'Data & Analytics'),
        ('Design & UX', 'Design & UX'),
        ('DevOps & Cloud', 'DevOps & Cloud'),
        ('Digital Marketing', 'Digital Marketing'),
        ('Other', 'Other'),
    ]

    title = models.CharField(max_length=200, db_index=True)
    company = models.CharField(max_length=150, db_index=True)
    category = models.CharField(
        max_length=100,
        choices=CATEGORY_CHOICES,
        default='Software Engineering',
    )
    location = models.CharField(max_length=150, db_index=True)
    description = models.TextField()
    required_skills = models.JSONField(default=list, blank=True)
    experience = models.CharField(max_length=80)
    experience_years_min = models.PositiveSmallIntegerField(default=0)
    salary_range = models.CharField(max_length=100, blank=True)
    salary_min = models.PositiveIntegerField(default=0)
    work_mode = models.CharField(
        max_length=20,
        choices=WORK_MODE_CHOICES,
        default='Hybrid',
        db_index=True,
    )
    employment_type = models.CharField(
        max_length=30,
        choices=EMPLOYMENT_TYPE_CHOICES,
        default='Full-time',
    )
    education_requirement = models.CharField(max_length=200, blank=True)
    application_url = models.URLField(max_length=500, blank=True)
    is_sample = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True, db_index=True)
    posted_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='posted_jobs',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['is_active', '-created_at']),
            models.Index(fields=['work_mode', 'location']),
        ]
        verbose_name = 'Job'
        verbose_name_plural = 'Jobs'

    def __str__(self):
        return f'{self.title} at {self.company}'


class JobMatch(models.Model):
    """Computed compatibility score between a user's resume and a job."""

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='job_matches',
    )
    resume = models.ForeignKey(
        Resume,
        on_delete=models.CASCADE,
        related_name='job_matches',
    )
    job = models.ForeignKey(
        Job,
        on_delete=models.CASCADE,
        related_name='matches',
    )
    match_score = models.PositiveSmallIntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    matched_skills = models.JSONField(default=list, blank=True)
    missing_skills = models.JSONField(default=list, blank=True)
    relevant_experience = models.TextField(blank=True)
    improvement_suggestions = models.JSONField(default=list, blank=True)
    score_breakdown = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-match_score', '-updated_at']
        unique_together = ('resume', 'job')
        indexes = [
            models.Index(fields=['user', '-match_score']),
        ]
        verbose_name = 'Job Match'
        verbose_name_plural = 'Job Matches'

    def __str__(self):
        return f'{self.resume.title} -> {self.job.title} ({self.match_score}%)'
