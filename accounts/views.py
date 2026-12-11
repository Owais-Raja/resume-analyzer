from django.contrib import messages
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import ProfileUpdateForm, StyledPasswordChangeForm, UserLoginForm, UserRegistrationForm
from .models import UserProfile


def register_view(request):
    """Handle new Job Seeker registration."""
    if request.user.is_authenticated:
        return redirect('dashboard:index')

    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user, backend='accounts.backends.EmailOrUsernameBackend')
            messages.success(
                request,
                f'Welcome aboard, {user.profile.full_name}! Your account has been created.',
            )
            return redirect('dashboard:index')
        messages.error(request, 'Please correct the highlighted errors below.')
    else:
        form = UserRegistrationForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    """Authenticate an existing user by email or username."""
    if request.user.is_authenticated:
        return redirect('dashboard:index')

    next_url = request.GET.get('next') or request.POST.get('next') or ''

    if request.method == 'POST':
        form = UserLoginForm(request.POST)
        if form.is_valid():
            identifier = form.cleaned_data['email'].strip()
            password = form.cleaned_data['password']
            user = authenticate(request, username=identifier, password=password)
            if user is not None:
                login(request, user)
                display_name = getattr(getattr(user, 'profile', None), 'full_name', '') or user.username
                messages.success(request, f'Welcome back, {display_name}!')
                if next_url and next_url.startswith('/') and not next_url.startswith('//'):
                    return redirect(next_url)
                return redirect('dashboard:index')
            messages.error(request, 'Invalid email/username or password. Please try again.')
    else:
        form = UserLoginForm()

    return render(request, 'accounts/login.html', {'form': form, 'next': next_url})


def logout_view(request):
    """Log out the current user via POST (or redirect safely)."""
    if request.method == 'POST':
        logout(request)
        messages.info(request, 'You have been securely logged out.')
        return redirect('core:landing')
    if request.user.is_authenticated:
        logout(request)
        messages.info(request, 'You have been securely logged out.')
    return redirect('core:landing')


@login_required
def profile_view(request):
    """Manage user profile details, career preferences, and password."""
    profile, _ = UserProfile.objects.get_or_create(
        user=request.user,
        defaults={
            'full_name': request.user.get_full_name() or request.user.username,
            'email': request.user.email or '',
        },
    )

    profile_form = ProfileUpdateForm(instance=profile, user=request.user)
    password_form = StyledPasswordChangeForm(user=request.user)

    if request.method == 'POST':
        action = request.POST.get('action', 'update_profile')
        if action == 'change_password':
            password_form = StyledPasswordChangeForm(user=request.user, data=request.POST)
            if password_form.is_valid():
                user = password_form.save()
                update_session_auth_hash(request, user)
                messages.success(request, 'Your password has been updated successfully.')
                return redirect('accounts:profile')
            messages.error(request, 'Please fix the password errors below.')
        else:
            profile_form = ProfileUpdateForm(
                request.POST,
                request.FILES,
                instance=profile,
                user=request.user,
            )
            if profile_form.is_valid():
                updated_profile = profile_form.save()
                # Sync email and name back to User model
                request.user.email = updated_profile.email
                parts = updated_profile.full_name.strip().split(None, 1)
                request.user.first_name = parts[0][:150] if parts else ''
                request.user.last_name = parts[1][:150] if len(parts) > 1 else ''
                request.user.save(update_fields=['email', 'first_name', 'last_name'])
                messages.success(request, 'Your profile has been saved.')
                return redirect('accounts:profile')
            messages.error(request, 'Please correct the errors in your profile form.')

    return render(request, 'accounts/profile.html', {
        'profile': profile,
        'profile_form': profile_form,
        'password_form': password_form,
    })
