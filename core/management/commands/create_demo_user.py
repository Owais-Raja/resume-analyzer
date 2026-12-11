import getpass
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from accounts.models import UserProfile


class Command(BaseCommand):
    help = 'Create an optional local demo Job Seeker account without hardcoded production credentials.'

    def add_arguments(self, parser):
        parser.add_argument('--email', default='demo.seeker@example.com', help='Email for the demo account')
        parser.add_argument('--name', default='Demo Job Seeker', help='Full name for the demo account')
        parser.add_argument('--password', default=None, help='Password (prompts securely if omitted)')

    def handle(self, *args, **options):
        email = options['email'].strip().lower()
        name = options['name'].strip()
        password = options['password']

        if not password:
            password = getpass.getpass('Enter password for demo user: ')

        if not password or len(password) < 8:
            self.stderr.write(self.style.ERROR('Password must be at least 8 characters.'))
            return

        username = email.split('@')[0]
        user, created = User.objects.get_or_create(
            email=email,
            defaults={'username': username},
        )
        user.set_password(password)
        user.save()

        profile, _ = UserProfile.objects.get_or_create(user=user)
        profile.full_name = name
        profile.email = email
        profile.role = UserProfile.ROLE_JOB_SEEKER
        profile.preferred_role = 'Full Stack Developer'
        profile.preferred_location = 'Remote'
        profile.skills = 'Python, Django, JavaScript, SQL, Git'
        profile.save()

        verb = 'created' if created else 'updated'
        self.stdout.write(self.style.SUCCESS(f'Demo user "{email}" {verb} successfully.'))
