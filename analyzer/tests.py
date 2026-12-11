from unittest.mock import MagicMock, patch
from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from django.urls import reverse

from analyzer.models import ResumeAnalysis
from analyzer.services.ai_service import (
    analyze_resume_with_ai,
    validate_and_normalize_report,
)
from resumes.models import Resume


class AnalyzerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='anauser',
            email='ana@example.com',
            password='StrongPassword123!',
        )
        self.client.force_login(self.user)
        self.resume = Resume.objects.create(
            user=self.user,
            title='Python Resume v1',
            original_filename='python_v1.pdf',
            file_type='pdf',
            extracted_text=(
                'Jordan Lee\njordan@example.com\n555-321-7890\n'
                'Professional Summary\nPython developer building web applications.\n'
                'Skills\nPython, Django, SQL, PostgreSQL, Git, REST API\n'
                'Experience\nBackend Intern - Improved API latency by 25%.\n'
                'Education\nB.S. Computer Science\n'
                'Projects\nBuilt an e-commerce backend with Django.'
            ),
            parsed_data={
                'full_name': 'Jordan Lee',
                'email': 'jordan@example.com',
                'phone': '555-321-7890',
                'skills': ['Python', 'Django', 'SQL', 'PostgreSQL', 'Git', 'REST API'],
                'education': ['B.S. Computer Science'],
                'work_experience': ['Backend Intern - Improved API latency by 25%.'],
                'projects': ['Built an e-commerce backend with Django.'],
                'certifications': [],
                'achievements': [],
                'professional_summary': 'Python developer building web applications.',
            },
            version=1,
        )

    @override_settings(AI_DEMO_MODE=True, XAI_API_KEY='')
    def test_successful_demo_analysis_via_view(self):
        res = self.client.post(reverse('analyzer:start', args=[self.resume.pk]), {
            'target_role': 'Python Developer',
        })
        analysis = ResumeAnalysis.objects.get(user=self.user, resume=self.resume)
        self.assertRedirects(res, reverse('analyzer:report', args=[analysis.pk]))
        self.assertEqual(analysis.analysis_mode, ResumeAnalysis.MODE_DEMO)
        self.assertGreater(analysis.ats_score, 0)
        self.assertIn('Python', analysis.matched_skills)

        # PDF download works
        pdf_res = self.client.get(reverse('analyzer:report_pdf', args=[analysis.pk]))
        self.assertEqual(pdf_res.status_code, 200)
        self.assertEqual(pdf_res['Content-Type'], 'application/pdf')

    def test_ai_response_validation_rejects_invalid_payload(self):
        with self.assertRaises(ValueError):
            validate_and_normalize_report(['not', 'a', 'dict'], 'Python Developer', 'GROK')
        with self.assertRaises(ValueError):
            validate_and_normalize_report({'summary': 'missing scores'}, 'Python Developer', 'GROK')

    @override_settings(AI_DEMO_MODE=False, XAI_API_KEY='')
    def test_missing_api_key_falls_back_to_demo_mode(self):
        report, msg = analyze_resume_with_ai(
            self.resume.extracted_text,
            self.resume.parsed_data,
            'Backend Developer',
        )
        self.assertEqual(report['analysis_mode'], 'DEMO')
        self.assertIn('Demo Mode', msg)

    @override_settings(AI_DEMO_MODE=False, XAI_API_KEY='fake-test-key')
    @patch('requests.post')
    def test_successful_grok_api_response_is_parsed(self, mock_post):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'choices': [{
                'message': {
                    'content': (
                        '{"ats_score": 88, "section_scores": {"skills": 90, "experience": 85, '
                        '"education": 90, "projects": 85, "keywords": 86, "formatting": 90}, '
                        '"matched_skills": ["Python", "Django"], "missing_skills": ["Docker"], '
                        '"keywords": {"found": ["Python"], "missing": ["CI/CD"]}, '
                        '"suggestions": ["Add Docker experience."], '
                        '"strengths": ["Strong backend stack"], "weaknesses": ["Missing DevOps"], '
                        '"summary": "Solid Python backend profile."}'
                    )
                }
            }]
        }
        mock_post.return_value = mock_response

        report, msg = analyze_resume_with_ai(
            self.resume.extracted_text,
            self.resume.parsed_data,
            'Python Developer',
        )
        self.assertEqual(report['analysis_mode'], 'GROK')
        self.assertEqual(report['ats_score'], 88)
        self.assertIn('Grok AI', msg)

    @override_settings(AI_DEMO_MODE=False, XAI_API_KEY='fake-test-key')
    @patch('requests.post')
    def test_invalid_grok_json_or_http_error_falls_back_safely(self, mock_post):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'choices': [{'message': {'content': 'INVALID NOT JSON {{{'}}]
        }
        mock_post.return_value = mock_response

        report, msg = analyze_resume_with_ai(
            self.resume.extracted_text,
            self.resume.parsed_data,
            'Python Developer',
        )
        self.assertEqual(report['analysis_mode'], 'DEMO')
        self.assertIn('Demo Mode', msg)

        mock_post.return_value = MagicMock(status_code=403, text='Credits exhausted')
        report2, msg2 = analyze_resume_with_ai(
            self.resume.extracted_text,
            self.resume.parsed_data,
            'Python Developer',
        )
        self.assertEqual(report2['analysis_mode'], 'DEMO')
        self.assertIn('Demo Mode', msg2)
