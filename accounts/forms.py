import uuid
from django import forms
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

from .models import UserProfile


class UserRegistrationForm(forms.Form):
    """Registration form requiring full name, email, password, and confirmation."""

    full_name = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'e.g., Alex Morgan',
            'autocomplete': 'name',
        }),
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'name@example.com',
            'autocomplete': 'email',
        }),
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'Create a strong password (min 8 chars)',
            'autocomplete': 'new-password',
        }),
    )
    confirm_password = forms.CharField(
        label='Confirm Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'Re-enter your password',
            'autocomplete': 'new-password',
        }),
    )

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError('An account with this email address already exists.')
        return email

    def clean_password(self):
        password = self.cleaned_data.get('password', '')
        validate_password(password)
        return password

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')
        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', 'Passwords do not match.')
        return cleaned_data

    def save(self):
        full_name = self.cleaned_data['full_name'].strip()
        email = self.cleaned_data['email']
        password = self.cleaned_data['password']

        base_username = email.split('@')[0][:20] or 'user'
        username = base_username
        while User.objects.filter(username__iexact=username).exists():
            username = f'{base_username}_{uuid.uuid4().hex[:6]}'

        parts = full_name.split(None, 1)
        first_name = parts[0] if parts else ''
        last_name = parts[1] if len(parts) > 1 else ''

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name[:150],
            last_name=last_name[:150],
        )
        profile, _ = UserProfile.objects.get_or_create(user=user)
        profile.full_name = full_name
        profile.email = email
        # Always enforce Job Seeker role on self-registration; never trust client role input.
        profile.role = UserProfile.ROLE_JOB_SEEKER
        profile.save()
        return user


class UserLoginForm(forms.Form):
    """Login form supporting email or username authentication."""

    email = forms.CharField(
        label='Email or Username',
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'name@example.com',
            'autocomplete': 'username',
        }),
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'Enter your password',
            'autocomplete': 'current-password',
        }),
    )


class ProfileUpdateForm(forms.ModelForm):
    """Form for updating user profile and job preferences."""

    class Meta:
        model = UserProfile
        fields = [
            'full_name',
            'email',
            'phone',
            'profile_picture',
            'preferred_role',
            'preferred_location',
            'experience_level',
            'work_mode_preference',
            'expected_salary',
            'skills',
            'education',
        ]
        widgets = {
            'full_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+1 (555) 000-0000'}),
            'profile_picture': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
            'preferred_role': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Full Stack Developer'}),
            'preferred_location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., New York, NY or Remote'}),
            'experience_level': forms.Select(attrs={'class': 'form-select'}),
            'work_mode_preference': forms.Select(attrs={'class': 'form-select'}),
            'expected_salary': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., $85,000 - $110,000'}),
            'skills': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Python, Django, SQL, JavaScript, REST APIs, Git',
            }),
            'education': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'B.S. in Computer Science, University Name (2024)',
            }),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        qs = User.objects.filter(email__iexact=email)
        if self.user is not None:
            qs = qs.exclude(pk=self.user.pk)
        if qs.exists():
            raise ValidationError('This email is already in use by another account.')
        return email

    def clean_profile_picture(self):
        pic = self.cleaned_data.get('profile_picture')
        if pic and hasattr(pic, 'size'):
            if pic.size > 2 * 1024 * 1024:
                raise ValidationError('Profile picture must be smaller than 2 MB.')
        return pic


class StyledPasswordChangeForm(PasswordChangeForm):
    """PasswordChangeForm styled with Bootstrap 5 classes."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'
