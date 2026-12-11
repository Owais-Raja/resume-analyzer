from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from jobs.models import Job, JobMatch
from jobs.services.matcher import compute_job_match
from resumes.models import Resume


class JobMatchingTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='jobuser',
            email='jobuser@example.com',
            password='StrongPassword123!',
        )
        self.client.force_login(self.user)
        self.resume = Resume.objects.create(
            user=self.user,
            title='Django Dev Resume',
            original_filename='cv.pdf',
            file_type='pdf',
            extracted_text='Python Django PostgreSQL REST API Git Docker 2 years experience B.S. Computer Science',
            parsed_data={
                'skills': ['Python', 'Django', 'PostgreSQL', 'REST API', 'Git', 'Docker'],
                'work_experience': ['2 years Python backend engineering'],
                'education': ['B.S. Computer Science'],
            },
            version=1,
        )
        self.python_job = Job.objects.create(
            title='Python Developer (Sample Opportunity)',
            company='Test Labs',
            location='Remote',
            work_mode='Remote',
            experience='1-3 years',
            experience_years_min=1,
            salary_range='$90,000',
            salary_min=90000,
            required_skills=['Python', 'Django', 'PostgreSQL', 'Git'],
            description='Build Python and Django backend services.',
            is_sample=True,
        )
        self.design_job = Job.objects.create(
            title='UI/UX Designer (Sample Opportunity)',
            company='Design Studio',
            location='New York, NY',
            work_mode='Onsite',
            experience='2-4 years',
            experience_years_min=2,
            salary_range='$75,000',
            salary_min=75000,
            required_skills=['Figma', 'Wireframing', 'Prototyping', 'User Research'],
            description='Design user interfaces in Figma.',
            is_sample=True,
        )

    def test_job_listing_and_filtering(self):
        res = self.client.get(reverse('jobs:list'), {'work_mode': 'Remote', 'q': 'Python'})
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'Python Developer')
        self.assertNotContains(res, 'UI/UX Designer')

    def test_match_score_calculation_ranks_relevant_job_higher(self):
        py_match = compute_job_match(self.resume, self.python_job)
        ux_match = compute_job_match(self.resume, self.design_job)
        self.assertGreater(py_match['match_score'], ux_match['match_score'])
        self.assertEqual(set(py_match['matched_skills']), {'Python', 'Django', 'PostgreSQL', 'Git'})

    def test_job_match_post_creates_job_match_records(self):
        res = self.client.post(reverse('jobs:match'), {
            'resume': self.resume.pk,
            'work_mode': 'Remote',
        })
        self.assertEqual(res.status_code, 200)
        self.assertTrue(JobMatch.objects.filter(user=self.user, job=self.python_job).exists())
