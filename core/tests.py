from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from jobs.models import Job


class CoreAndAdminTests(TestCase):
    def setUp(self):
        self.regular_user = User.objects.create_user(
            username='seeker',
            email='seeker@example.com',
            password='StrongPassword123!',
        )
        self.admin_user = User.objects.create_superuser(
            username='adminuser',
            email='admin@example.com',
            password='AdminPassword123!',
        )

    def test_landing_page_loads(self):
        res = self.client.get(reverse('core:landing'))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'Your Resume. Your Career. Powered by AI.')

    def test_admin_panel_permission_checks(self):
        # Regular job seeker gets 403 Forbidden
        self.client.force_login(self.regular_user)
        self.assertEqual(self.client.get(reverse('core:admin_dashboard')).status_code, 403)
        self.assertEqual(self.client.get(reverse('core:admin_jobs')).status_code, 403)

        # Admin superuser gets 200 OK
        self.client.force_login(self.admin_user)
        self.assertEqual(self.client.get(reverse('core:admin_dashboard')).status_code, 200)
        self.assertEqual(self.client.get(reverse('core:admin_users')).status_code, 200)
        self.assertEqual(self.client.get(reverse('core:admin_analytics')).status_code, 200)

    def test_admin_can_create_and_delete_job(self):
        self.client.force_login(self.admin_user)
        create_res = self.client.post(reverse('core:admin_jobs'), {
            'title': 'Admin Created Role',
            'company': 'Admin Corp',
            'category': 'Software Engineering',
            'location': 'Remote',
            'work_mode': 'Remote',
            'employment_type': 'Full-time',
            'experience': '2-4 years',
            'experience_years_min': 2,
            'salary_range': '$95,000',
            'salary_min': 95000,
            'required_skills_text': 'Python, Django, SQL',
            'education_requirement': 'B.S. CS',
            'application_url': 'https://example.com/apply',
            'description': 'Test description',
            'is_sample': True,
            'is_active': True,
        })
        self.assertRedirects(create_res, reverse('core:admin_jobs'))
        job = Job.objects.get(title='Admin Created Role')

        del_res = self.client.post(reverse('core:admin_job_delete', args=[job.pk]))
        self.assertRedirects(del_res, reverse('core:admin_jobs'))
        self.assertFalse(Job.objects.filter(pk=job.pk).exists())
