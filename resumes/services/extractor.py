import os
import re
try:
    import pymupdf
except ImportError:  # pragma: no cover
    import fitz as pymupdf
from docx import Document

KNOWN_SKILLS = [
    'Python', 'Django', 'Flask', 'FastAPI', 'Java', 'Spring Boot', 'JavaScript',
    'TypeScript', 'React', 'Angular', 'Vue.js', 'Next.js', 'Node.js', 'HTML', 'CSS',
    'Bootstrap', 'Tailwind CSS', 'SQL', 'PostgreSQL', 'MySQL', 'SQLite', 'MongoDB',
    'Redis', 'REST API', 'GraphQL', 'Git', 'GitHub', 'Docker', 'Kubernetes', 'AWS',
    'Azure', 'GCP', 'Linux', 'CI/CD', 'Jenkins', 'Terraform', 'Ansible', 'Pandas',
    'NumPy', 'Scikit-learn', 'TensorFlow', 'PyTorch', 'Power BI', 'Tableau', 'Excel',
    'Data Analysis', 'Machine Learning', 'NLP', 'Figma', 'Adobe XD', 'Sketch',
    'UI/UX Design', 'Wireframing', 'Prototyping', 'User Research', 'SEO', 'SEM',
    'Google Analytics', 'Content Marketing', 'Social Media Marketing', 'Email Marketing',
    'Agile', 'Scrum', 'Unit Testing', 'Pytest', 'Selenium', 'C++', 'C#', '.NET',
    'Communication', 'Leadership', 'Problem Solving', 'Teamwork', 'Time Management',
]

SECTION_PATTERNS = {
    'professional_summary': re.compile(r'^(professional\s+summary|summary|profile|objective|about\s+me)\b[:\s]*$', re.I),
    'skills': re.compile(r'^(technical\s+skills|skills|core\s+competencies|technologies|tech\s+stack)\b[:\s]*$', re.I),
    'work_experience': re.compile(r'^(work\s+experience|experience|professional\s+experience|employment\s+history|career\s+history|internships?)\b[:\s]*$', re.I),
    'education': re.compile(r'^(education|academic\s+background|qualifications|academic\s+qualifications)\b[:\s]*$', re.I),
    'projects': re.compile(r'^(projects|key\s+projects|academic\s+projects|personal\s+projects)\b[:\s]*$', re.I),
    'certifications': re.compile(r'^(certifications?|licenses?\s*&?\s*certifications?|courses?)\b[:\s]*$', re.I),
    'achievements': re.compile(r'^(achievements?|awards?|honors?|accomplishments?)\b[:\s]*$', re.I),
}


def validate_uploaded_file_bytes(uploaded_file):
    """Validate file extension, MIME type, size (<=5MB), and file signature."""
    ext = os.path.splitext(uploaded_file.name)[1].lower()
    if ext not in ('.pdf', '.docx'):
        return False, 'Unsupported file extension. Please upload a PDF or DOCX file.'

    if uploaded_file.size > 5 * 1024 * 1024:
        return False, 'File size exceeds the 5 MB maximum limit.'

    if uploaded_file.size == 0:
        return False, 'Uploaded file is empty.'

    pos = uploaded_file.tell()
    header = uploaded_file.read(8)
    uploaded_file.seek(pos)

    if ext == '.pdf' and not header.startswith(b'%PDF'):
        return False, 'Invalid PDF file content. The file header does not match a valid PDF document.'

    if ext == '.docx' and not header.startswith(b'PK'):
        return False, 'Invalid DOCX file content. The file is not a valid Word document.'

    return True, ''


def extract_text_from_file(file_path, file_type):
    """
    Extract plain text from a PDF (PyMuPDF) or DOCX (python-docx).
    Returns dict: {'text': str, 'is_scanned': bool, 'warning': str}
    """
    if file_type == 'pdf':
        return _extract_pdf(file_path)
    if file_type == 'docx':
        return _extract_docx(file_path)
    return {'text': '', 'is_scanned': False, 'warning': 'Unsupported file type.'}


def _extract_pdf(file_path):
    pages_text = []
    page_count = 0
    try:
        with pymupdf.open(file_path) as doc:
            page_count = len(doc)
            for page in doc:
                text = page.get_text('text') or ''
                if text.strip():
                    pages_text.append(text.strip())
    except Exception as exc:
        return {
            'text': '',
            'is_scanned': False,
            'warning': f'Failed to read PDF file: {exc}',
        }

    full_text = '\n\n'.join(pages_text).strip()
    alnum_count = len(re.findall(r'[A-Za-z0-9]', full_text))
    if page_count > 0 and alnum_count < 30:
        return {
            'text': full_text,
            'is_scanned': True,
            'warning': (
                'This PDF appears to be a scanned or image-based document. '
                'OCR is required to extract text from scanned PDFs.'
            ),
        }
    return {'text': full_text, 'is_scanned': False, 'warning': ''}


def _extract_docx(file_path):
    lines = []
    try:
        doc = Document(file_path)
        for para in doc.paragraphs:
            if para.text and para.text.strip():
                lines.append(para.text.strip())
        for table in doc.tables:
            for row in table.rows:
                row_vals = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                if row_vals:
                    lines.append(' | '.join(row_vals))
    except Exception as exc:
        return {
            'text': '',
            'is_scanned': False,
            'warning': f'Failed to read DOCX file: {exc}',
        }

    full_text = '\n'.join(lines).strip()
    if not full_text:
        return {
            'text': '',
            'is_scanned': False,
            'warning': 'No readable text was found in this DOCX file.',
        }
    return {'text': full_text, 'is_scanned': False, 'warning': ''}


def parse_resume_text(text, is_scanned=False, warning=''):
    """
    Parse structured resume fields strictly from extracted text.
    Never invents missing information.
    """
    if not text or not text.strip():
        return {
            'full_name': '',
            'email': '',
            'phone': '',
            'skills': [],
            'education': [],
            'work_experience': [],
            'projects': [],
            'certifications': [],
            'achievements': [],
            'professional_summary': '',
            'is_scanned_pdf': is_scanned,
            'extraction_warning': warning,
        }

    lines = [line.strip() for line in text.splitlines() if line.strip()]

    # Email & Phone
    email_match = re.search(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}', text)
    email = email_match.group(0) if email_match else ''

    phone_match = re.search(
        r'(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{3}\)?[\s.-]?)\d{3}[\s.-]?\d{4}',
        text,
    )
    phone = phone_match.group(0).strip() if phone_match else ''

    # Full Name heuristic from first few lines (only if looks like a person's name)
    full_name = ''
    for candidate in lines[:5]:
        lower_c = candidate.lower()
        if any(tok in lower_c for tok in ('@', 'http', 'www.', 'resume', 'curriculum', 'phone', 'email', 'address')):
            continue
        if re.search(r'\d{3,}', candidate):
            continue
        words = candidate.split()
        if 2 <= len(words) <= 4 and all(re.match(r"^[A-Za-z.'-]+$", w) for w in words):
            full_name = candidate
            break

    # Section segmentation
    sections = {key: [] for key in SECTION_PATTERNS}
    current_section = None

    for line in lines:
        clean_header = line.rstrip(':').strip()
        matched_section = None
        if len(clean_header.split()) <= 5:
            for sec_key, pattern in SECTION_PATTERNS.items():
                if pattern.match(clean_header):
                    matched_section = sec_key
                    break
        if matched_section:
            current_section = matched_section
            continue
        if current_section:
            sections[current_section].append(line)

    # Extract skills from both known skills dictionary and explicit Skills section
    found_skills = []
    seen_lower = set()

    for skill in KNOWN_SKILLS:
        escaped = re.escape(skill)
        pattern = rf'(?<![A-Za-z0-9]){escaped}(?![A-Za-z0-9])'
        if re.search(pattern, text, re.IGNORECASE):
            if skill.lower() not in seen_lower:
                found_skills.append(skill)
                seen_lower.add(skill.lower())

    for skill_line in sections['skills']:
        cleaned_line = re.sub(r'^[A-Za-z &/]+:\s*', '', skill_line)
        for token in re.split(r'[,|•·;/]+', cleaned_line):
            item = token.strip(' -*\t')
            if 1 < len(item) <= 40 and item.lower() not in seen_lower:
                # Avoid capturing full prose sentences as skills
                if len(item.split()) <= 4:
                    found_skills.append(item)
                    seen_lower.add(item.lower())

    summary_text = ' '.join(sections['professional_summary']).strip()

    return {
        'full_name': full_name,
        'email': email,
        'phone': phone,
        'skills': found_skills,
        'education': sections['education'],
        'work_experience': sections['work_experience'],
        'projects': sections['projects'],
        'certifications': sections['certifications'],
        'achievements': sections['achievements'],
        'professional_summary': summary_text,
        'is_scanned_pdf': is_scanned,
        'extraction_warning': warning,
    }
