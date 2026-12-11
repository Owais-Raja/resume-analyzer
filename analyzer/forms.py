from django import forms

from analyzer.models import ResumeAnalysis
from resumes.models import Resume


class ResumeAnalyzeForm(forms.Form):
    """Form to select an uploaded resume and target role for ATS analysis."""

    resume = forms.ModelChoiceField(
        queryset=Resume.objects.none(),
        widget=forms.Select(attrs={'class': 'form-select form-select-lg'}),
        empty_label='Choose an uploaded resume...',
    )
    target_role = forms.ChoiceField(
        choices=ResumeAnalysis.TARGET_ROLE_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select form-select-lg'}),
    )

    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['resume'].queryset = Resume.objects.filter(user=user).order_by('-uploaded_at')
