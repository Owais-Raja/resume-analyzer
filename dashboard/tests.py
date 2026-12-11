from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class DashboardTests(TestCase):
    def test_dashboard_requires_login_and_renders_for_authenticated_user(self):
        anon_res = self.client.get(reverse('dashboard:index'))
        self.assertEqual(anon_res.status_code, 302)

        user = User.objects.create_user(
            username='dashuser',
            email='dash@example.com',
            password='StrongPassword123!',
        )
        self.client.force_login(user)
        res = self.client.get(reverse('dashboard:index'))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'Total Resumes Uploaded')
