import os
from django import forms
from django.core.exceptions import ValidationError

from resumes.models import Resume
from resumes.services.extractor import validate_uploaded_file_bytes


class ResumeUploadForm(forms.ModelForm):
    """Form for uploading PDF/DOCX resumes with strict validation."""

    class Meta:
        model = Resume
        fields = ['title', 'file']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Full Stack Developer Resume - Fall',
            }),
            'file': forms.FileInput(attrs={
                'class': 'form-control d-none',
                'accept': '.pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['title'].required = False

    def clean_file(self):
        uploaded_file = self.cleaned_data.get('file')
        if not uploaded_file:
            raise ValidationError('Please select a PDF or DOCX resume file.')
        valid, error_msg = validate_uploaded_file_bytes(uploaded_file)
        if not valid:
            raise ValidationError(error_msg)
        return uploaded_file

    def clean_title(self):
        title = (self.cleaned_data.get('title') or '').strip()
        uploaded_file = self.cleaned_data.get('file')
        if not title and uploaded_file:
            title = os.path.splitext(uploaded_file.name)[0]
        return title[:200] or 'Untitled Resume'


class ResumeRenameForm(forms.ModelForm):
    """Form for renaming an existing resume version."""

    class Meta:
        model = Resume
        fields = ['title']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'required': True}),
        }
