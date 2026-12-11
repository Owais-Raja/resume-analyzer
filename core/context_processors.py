from django.conf import settings


def global_settings(request):
    """Expose non-sensitive application flags to templates."""
    ai_key_configured = bool(
        settings.XAI_API_KEY
        and settings.XAI_API_KEY != 'your_xai_grok_api_key_here'
    )
    is_admin_user = False
    if request.user.is_authenticated:
        profile = getattr(request.user, 'profile', None)
        is_admin_user = bool(
            request.user.is_superuser
            or request.user.is_staff
            or (profile and profile.role == 'admin')
        )
    return {
        'APP_NAME': 'AI Resume Analyzer & Job Matcher',
        'AI_DEMO_MODE': settings.AI_DEMO_MODE or not ai_key_configured,
        'AI_KEY_CONFIGURED': ai_key_configured,
        'IS_ADMIN_USER': is_admin_user,
    }
