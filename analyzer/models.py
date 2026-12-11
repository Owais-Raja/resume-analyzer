from django.contrib.auth.models import User
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from resumes.models import Resume


class ResumeAnalysis(models.Model):
    """Structured AI or deterministic demo analysis report for a Resume."""

    TARGET_ROLE_CHOICES = [
        ('Frontend Developer', 'Frontend Developer'),
        ('Backend Developer', 'Backend Developer'),
        ('Full Stack Developer', 'Full Stack Developer'),
        ('Software Engineer', 'Software Engineer'),
        ('Data Analyst', 'Data Analyst'),
        ('UI/UX Designer', 'UI/UX Designer'),
        ('DevOps Engineer', 'DevOps Engineer'),
        ('Python Developer', 'Python Developer'),
        ('Java Developer', 'Java Developer'),
        ('Digital Marketing Specialist', 'Digital Marketing Specialist'),
    ]

    MODE_GROK = 'GROK'
    MODE_DEMO = 'DEMO'
    ANALYSIS_MODE_CHOICES = [
        (MODE_GROK, 'Grok AI'),
        (MODE_DEMO, 'Demo Mode'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='analyses',
    )
    resume = models.ForeignKey(
        Resume,
        on_delete=models.CASCADE,
        related_name='analyses',
    )
    target_role = models.CharField(
        max_length=120,
        choices=TARGET_ROLE_CHOICES,
        db_index=True,
    )
    ats_score = models.PositiveSmallIntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    section_scores = models.JSONField(default=dict, blank=True)
    matched_skills = models.JSONField(default=list, blank=True)
    missing_skills = models.JSONField(default=list, blank=True)
    recommended_skills = models.JSONField(default=list, blank=True)
    technical_skills = models.JSONField(default=list, blank=True)
    soft_skills = models.JSONField(default=list, blank=True)
    keywords = models.JSONField(default=dict, blank=True)
    suggestions = models.JSONField(default=list, blank=True)
    strengths = models.JSONField(default=list, blank=True)
    weaknesses = models.JSONField(default=list, blank=True)
    summary = models.TextField(blank=True)
    complete_report = models.JSONField(default=dict, blank=True)
    analysis_mode = models.CharField(
        max_length=20,
        choices=ANALYSIS_MODE_CHOICES,
        default=MODE_DEMO,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['resume', '-created_at']),
        ]
        verbose_name = 'Resume Analysis'
        verbose_name_plural = 'Resume Analyses'

    def __str__(self):
        return f'{self.resume.title} - {self.target_role} ({self.ats_score}%)'

    @property
    def is_demo_mode(self):
        return self.analysis_mode == self.MODE_DEMO
