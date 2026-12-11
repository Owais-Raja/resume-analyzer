from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import UserProfile


@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    """Ensure every User has a corresponding UserProfile."""
    default_role = (
        UserProfile.ROLE_ADMIN
        if (instance.is_superuser or instance.is_staff)
        else UserProfile.ROLE_JOB_SEEKER
    )
    full_name = instance.get_full_name().strip() or instance.username
    email = instance.email or ''

    profile, profile_created = UserProfile.objects.get_or_create(
        user=instance,
        defaults={
            'role': default_role,
            'full_name': full_name,
            'email': email,
        },
    )
    if not profile_created:
        updated = False
        if (instance.is_superuser or instance.is_staff) and profile.role != UserProfile.ROLE_ADMIN:
            profile.role = UserProfile.ROLE_ADMIN
            updated = True
        if email and not profile.email:
            profile.email = email
            updated = True
        if updated:
            profile.save(update_fields=['role', 'email', 'updated_at'])
