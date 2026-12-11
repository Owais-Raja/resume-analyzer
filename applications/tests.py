from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from applications.models import JobApplication


class ApplicationTrackerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='appuser',
            email='appuser@example.com',
            password='StrongPassword123!',
        )
        self.other_user = User.objects.create_user(
            username='otherapp',
            email='otherapp@example.com',
            password='StrongPassword123!',
        )
        self.client.force_login(self.user)

    def test_add_update_and_delete_application(self):
        add_res = self.client.post(reverse('applications:add'), {
            'job_title': 'Python Developer',
            'company': 'Acme Corp',
            'location': 'Remote',
            'status': 'Applied',
            'applied_date': '2026-10-01',
            'notes': 'Submitted via portal',
        })
        self.assertRedirects(add_res, reverse('applications:list'))
        app = JobApplication.objects.get(user=self.user, job_title='Python Developer')
        self.assertEqual(app.status, 'Applied')

        # Update status
        upd_res = self.client.post(reverse('applications:update', args=[app.pk]), {
            'quick_status_only': '1',
            'status': 'Interview Scheduled',
        })
        self.assertRedirects(upd_res, reverse('applications:list'))
        app.refresh_from_db()
        self.assertEqual(app.status, 'Interview Scheduled')
        self.assertEqual(len(app.status_history), 2)

        # Ownership enforcement
        self.client.force_login(self.other_user)
        self.assertEqual(self.client.post(reverse('applications:delete', args=[app.pk])).status_code, 404)

        # Delete by owner
        self.client.force_login(self.user)
        del_res = self.client.post(reverse('applications:delete', args=[app.pk]))
        self.assertRedirects(del_res, reverse('applications:list'))
        self.assertFalse(JobApplication.objects.filter(pk=app.pk).exists())
