from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from accounts.models import UserProfile


class AuthenticationTests(TestCase):
    def test_user_registration_creates_job_seeker_and_logs_in(self):
        response = self.client.post(reverse('accounts:register'), {
            'full_name': 'Jane Doe',
            'email': 'jane.doe@example.com',
            'password': 'StrongPassword123!',
            'confirm_password': 'StrongPassword123!',
        })
        self.assertRedirects(response, reverse('dashboard:index'))
        user = User.objects.get(email='jane.doe@example.com')
        self.assertEqual(user.profile.full_name, 'Jane Doe')
        self.assertEqual(user.profile.role, UserProfile.ROLE_JOB_SEEKER)

    def test_login_and_logout_flow(self):
        user = User.objects.create_user(
            username='samuser',
            email='sam@example.com',
            password='StrongPassword123!',
        )
        res = self.client.post(reverse('accounts:login'), {
            'email': 'sam@example.com',
            'password': 'StrongPassword123!',
        })
        self.assertRedirects(res, reverse('dashboard:index'))
        self.assertEqual(int(self.client.session['_auth_user_id']), user.pk)

        logout_res = self.client.post(reverse('accounts:logout'))
        self.assertRedirects(logout_res, reverse('core:landing'))
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_unauthorized_dashboard_and_profile_redirect(self):
        dash_res = self.client.get(reverse('dashboard:index'))
        self.assertEqual(dash_res.status_code, 302)
        self.assertIn(reverse('accounts:login'), dash_res.url)

        prof_res = self.client.get(reverse('accounts:profile'))
        self.assertEqual(prof_res.status_code, 302)
        self.assertIn(reverse('accounts:login'), prof_res.url)

    def test_profile_update_saves_fields(self):
        user = User.objects.create_user(
            username='profuser',
            email='prof@example.com',
            password='StrongPassword123!',
        )
        self.client.force_login(user)
        res = self.client.post(reverse('accounts:profile'), {
            'action': 'update_profile',
            'full_name': 'Updated Name',
            'email': 'prof@example.com',
            'phone': '555-123-4567',
            'preferred_role': 'Backend Developer',
            'preferred_location': 'Remote',
            'experience_level': 'Junior (1-3 yrs)',
            'work_mode_preference': 'Remote',
            'expected_salary': '$90,000',
            'skills': 'Python, Django, SQL',
            'education': 'B.S. Computer Science',
        })
        self.assertRedirects(res, reverse('accounts:profile'))
        user.profile.refresh_from_db()
        self.assertEqual(user.profile.full_name, 'Updated Name')
        self.assertEqual(user.profile.preferred_role, 'Backend Developer')
