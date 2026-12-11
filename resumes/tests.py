import io
import shutil
import tempfile
import pymupdf
from docx import Document
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from resumes.models import Resume


def make_test_pdf_bytes(text):
    doc = pymupdf.open()
    page = doc.new_page()
    if text:
        page.insert_text((72, 72), text)
    data = doc.tobytes()
    doc.close()
    return data


def make_test_docx_bytes(lines):
    doc = Document()
    for line in lines:
        doc.add_paragraph(line)
    buf = io.BytesIO()
    doc.save(buf)
    buf.seek(0)
    return buf.getvalue()


class ResumeTests(TestCase):
    def setUp(self):
        self.temp_media = tempfile.mkdtemp()
        self.override = override_settings(MEDIA_ROOT=self.temp_media)
        self.override.enable()
        self.user = User.objects.create_user(
            username='resuser',
            email='resuser@example.com',
            password='StrongPassword123!',
        )
        self.other_user = User.objects.create_user(
            username='otheruser',
            email='other@example.com',
            password='StrongPassword123!',
        )
        self.client.force_login(self.user)

    def tearDown(self):
        self.override.disable()
        shutil.rmtree(self.temp_media, ignore_errors=True)

    def test_valid_pdf_upload_and_extraction(self):
        pdf_bytes = make_test_pdf_bytes(
            'Alex Morgan\nalex@example.com\n(555) 234-5678\n'
            'Skills\nPython, Django, SQL, Git, Docker\n'
            'Education\nB.S. in Computer Science'
        )
        upload = SimpleUploadedFile('alex_resume.pdf', pdf_bytes, content_type='application/pdf')
        res = self.client.post(reverse('resumes:upload'), {'title': 'Backend CV', 'file': upload})
        self.assertEqual(res.status_code, 302)
        resume = Resume.objects.get(user=self.user, title='Backend CV')
        self.assertEqual(resume.file_type, 'pdf')
        self.assertFalse(resume.is_scanned)
        self.assertIn('Python', resume.parsed_data.get('skills', []))
        self.assertEqual(resume.parsed_data.get('email'), 'alex@example.com')

    def test_valid_docx_upload_and_extraction(self):
        docx_bytes = make_test_docx_bytes([
            'Taylor Swiftwater',
            'taylor@example.com | 555-987-6543',
            'Skills',
            'JavaScript, React, HTML, CSS, Git',
            'Projects',
            'Built an accessible portfolio dashboard.',
        ])
        upload = SimpleUploadedFile(
            'taylor_resume.docx',
            docx_bytes,
            content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        )
        res = self.client.post(reverse('resumes:upload'), {'title': 'Frontend CV', 'file': upload})
        self.assertEqual(res.status_code, 302)
        resume = Resume.objects.get(user=self.user, title='Frontend CV')
        self.assertEqual(resume.file_type, 'docx')
        self.assertIn('React', resume.parsed_data.get('skills', []))

    def test_scanned_pdf_flagged_gracefully(self):
        blank_pdf = make_test_pdf_bytes('')
        upload = SimpleUploadedFile('scanned.pdf', blank_pdf, content_type='application/pdf')
        res = self.client.post(reverse('resumes:upload'), {'title': 'Scanned CV', 'file': upload})
        self.assertEqual(res.status_code, 302)
        resume = Resume.objects.get(user=self.user, title='Scanned CV')
        self.assertTrue(resume.is_scanned)
        self.assertIn('OCR is required', resume.parsed_data.get('extraction_warning', ''))

    def test_invalid_file_extension_rejected(self):
        upload = SimpleUploadedFile('notes.txt', b'Just plain text', content_type='text/plain')
        res = self.client.post(reverse('resumes:upload'), {'title': 'Bad File', 'file': upload})
        self.assertEqual(res.status_code, 200)
        self.assertFalse(Resume.objects.filter(title='Bad File').exists())

    def test_resume_deletion_and_ownership_protection(self):
        pdf_bytes = make_test_pdf_bytes('Jane Doe\njane@example.com\nSkills\nPython, SQL')
        upload = SimpleUploadedFile('jane.pdf', pdf_bytes, content_type='application/pdf')
        self.client.post(reverse('resumes:upload'), {'title': 'My Resume', 'file': upload})
        resume = Resume.objects.get(user=self.user)

        # Other user cannot view or delete
        self.client.force_login(self.other_user)
        self.assertEqual(self.client.get(reverse('resumes:detail', args=[resume.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse('resumes:delete', args=[resume.pk])).status_code, 404)

        # Owner can delete
        self.client.force_login(self.user)
        del_res = self.client.post(reverse('resumes:delete', args=[resume.pk]))
        self.assertRedirects(del_res, reverse('resumes:list'))
        self.assertFalse(Resume.objects.filter(pk=resume.pk).exists())
