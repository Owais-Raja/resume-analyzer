from functools import wraps
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied


def admin_required(view_func):
    """Ensure the authenticated user has Administrator role or superuser/staff privileges."""

    @wraps(view_func)
    @login_required
    def _wrapped_view(request, *args, **kwargs):
        user = request.user
        profile = getattr(user, 'profile', None)
        is_admin = bool(
            user.is_superuser
            or user.is_staff
            or (profile and profile.role == 'admin')
        )
        if not is_admin:
            raise PermissionDenied('Administrator privileges are required to access this page.')
        return view_func(request, *args, **kwargs)

    return _wrapped_view
