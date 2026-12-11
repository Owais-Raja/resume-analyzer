from django import forms

from applications.models import JobApplication
from resumes.models import Resume


class JobApplicationForm(forms.ModelForm):
    """Form to add or update a job application."""

    class Meta:
        model = JobApplication
        fields = [
            'job_title',
            'company',
            'location',
            'resume',
            'status',
            'applied_date',
            'interview_date',
            'application_url',
            'notes',
        ]
        widgets = {
            'job_title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Full Stack Developer'}),
            'company': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., BrightPath EdTech'}),
            'location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Remote or Austin, TX'}),
            'resume': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'applied_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'interview_date': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'application_url': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://...'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Recruiter notes, follow-ups, interview prep...'}),
        }

    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['resume'].queryset = Resume.objects.filter(user=user).order_by('-uploaded_at')
        self.fields['resume'].required = False
