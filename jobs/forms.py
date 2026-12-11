from django import forms

from jobs.models import Job
from resumes.models import Resume


class JobMatchPreferenceForm(forms.Form):
    """Preferences form for running personalized resume-to-job matching."""

    resume = forms.ModelChoiceField(
        queryset=Resume.objects.none(),
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    preferred_role = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Python Developer'}),
    )
    location = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Remote, Austin, New York'}),
    )
    experience_level = forms.ChoiceField(
        required=False,
        choices=[
            ('', 'Any Experience'),
            ('0', 'Entry Level (0-1 yrs)'),
            ('2', 'Junior / Mid (2+ yrs)'),
            ('4', 'Mid / Senior (4+ yrs)'),
        ],
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    work_mode = forms.ChoiceField(
        required=False,
        choices=[('', 'Any Work Mode')] + Job.WORK_MODE_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    min_salary = forms.IntegerField(
        required=False,
        min_value=0,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g., 70000'}),
    )

    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['resume'].queryset = Resume.objects.filter(user=user).order_by('-uploaded_at')


class JobAdminForm(forms.ModelForm):
    """Form for administrators to add or edit job listings."""

    required_skills_text = forms.CharField(
        label='Required Skills (comma-separated)',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Python, Django, PostgreSQL, REST API, Docker',
        }),
    )

    class Meta:
        model = Job
        fields = [
            'title',
            'company',
            'category',
            'location',
            'work_mode',
            'employment_type',
            'experience',
            'experience_years_min',
            'salary_range',
            'salary_min',
            'education_requirement',
            'application_url',
            'description',
            'is_sample',
            'is_active',
        ]
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'company': forms.TextInput(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'location': forms.TextInput(attrs={'class': 'form-control'}),
            'work_mode': forms.Select(attrs={'class': 'form-select'}),
            'employment_type': forms.Select(attrs={'class': 'form-select'}),
            'experience': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., 1-3 years'}),
            'experience_years_min': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'salary_range': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '$80,000 - $105,000'}),
            'salary_min': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'education_requirement': forms.TextInput(attrs={'class': 'form-control'}),
            'application_url': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://example.com/careers/apply'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'is_sample': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk and self.instance.required_skills:
            self.fields['required_skills_text'].initial = ', '.join(self.instance.required_skills)

    def save(self, commit=True):
        job = super().save(commit=False)
        raw_skills = self.cleaned_data.get('required_skills_text', '')
        job.required_skills = [s.strip() for s in raw_skills.split(',') if s.strip()]
        if commit:
            job.save()
        return job
