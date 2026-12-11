# AI Resume Analyzer & Job Matcher

A full-stack, modular Python Django web application designed for academic capstone submission and local demonstration. It combines PDF/DOCX resume extraction, ATS compatibility scoring via xAI Grok AI (with an explicit deterministic Demo Mode fallback), personalized job matching, an interactive application tracker, and an administrator control center.

---

## Main Features

- **Landing Page & SaaS UI**: Responsive Bootstrap 5 interface with custom CSS, deep navy typography, indigo/purple gradients, feature overview, how-it-works guide, illustrative capability metrics, and FAQ.
- **User Authentication & Profiles**: Registration (Full Name, Email, Password, Confirm Password), Email/Username login, password change, profile picture upload, career preferences, and strict server-side role/ownership authorization (`Job Seeker` and `Administrator`).
- **Personalized User Dashboard**: Live SQLite-backed KPI cards, recommended next steps, and interactive Chart.js visualizations (ATS score history, application status distribution, and job match statistics).
- **Resume Upload & Extraction**: Drag-and-drop PDF and DOCX upload (max 5 MB, extension and magic-byte validation). Extracts text using **PyMuPDF** (`pymupdf`) and **python-docx**, detects scanned image-only PDFs gracefully with an OCR notice, and never fabricates missing fields.
- **AI Resume Analyzer**: Evaluates uploaded resumes against 10 target job roles across 6 ATS dimensions (`Skills`, `Experience`, `Education`, `Projects`, `Keywords`, `Formatting`). Uses **xAI Grok AI** (`https://api.x.ai/v1/chat/completions`) with strict JSON validation and prompt-injection defense, or automatically falls back to deterministic **Demo Mode** when `AI_DEMO_MODE=True` or `XAI_API_KEY` is unavailable. Includes PDF report export (`reportlab`) and side-by-side version comparison.
- **Job Matching Module**: Computes transparent compatibility percentages (skills, keywords, experience, role, and education) against clearly labeled sample/admin-managed jobs with search and preference filters.
- **Job Application Tracker**: Track roles across `Saved`, `Applied`, `Under Review`, `Interview Scheduled`, `Rejected`, and `Selected` with notes, dates, status history, and Chart.js funnel stats.
- **Custom Admin Dashboard & Django Admin**: Manage users, jobs, and platform-wide analytics (popular target roles, most common skills, application stats) restricted strictly to administrators.

---

## Technology Stack

- **Backend**: Python 3, Django, Django ORM, Django Forms, Django Authentication, Django Messages Framework
- **Frontend**: HTML5, CSS3, Bootstrap 5, Bootstrap Icons, JavaScript, Chart.js
- **Database**: SQLite (`db.sqlite3`)
- **AI Integration**: xAI Grok API (`requests`) + Deterministic Demo Mode
- **Document & PDF Processing**: PyMuPDF (`pymupdf`), `python-docx`, `Pillow`, `reportlab`, `python-dotenv`

---

## Project Structure

```text
ai_resume_project/
├── manage.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── config/                  # Django project settings, URLs, WSGI/ASGI
├── accounts/                # Auth, UserProfile, email/username backend, signals
├── dashboard/               # User overview dashboard & Chart.js aggregations
├── resumes/                 # Resume upload, PDF/DOCX extractor, version management
├── analyzer/                # xAI Grok AI & Demo Mode service, PDF report generator
├── jobs/                    # Job listings, matching engine, seed_jobs command
├── applications/            # Job application tracker & status history
├── core/                    # Landing page, custom admin panel, error handlers
├── templates/               # Inherited Django HTML templates & partials
├── static/                  # Custom CSS and JavaScript
└── media/                   # Uploaded resumes and profile pictures
```

---

## Local Setup Instructions

### 1. Prerequisites
- Python 3.10 or higher installed locally (`python --version`)

### 2. Navigate to Project & Create Virtual Environment
```bash
cd ai_resume_project
python -m venv venv
```

Activate the virtual environment:
- **Windows (PowerShell / CMD)**:
  ```bash
  venv\Scripts\activate
  ```
- **macOS / Linux**:
  ```bash
  source venv/bin/activate
  ```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Copy `.env.example` to `.env`:
- **Windows**: `copy .env.example .env`
- **macOS / Linux**: `cp .env.example .env`

Edit `.env` to configure Demo Mode or a real xAI Grok API key:
```env
SECRET_KEY=your-local-secret-key
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost

# Set AI_DEMO_MODE=False and provide XAI_API_KEY to use live xAI Grok AI
XAI_API_KEY=your_xai_grok_api_key_here
XAI_MODEL=grok-3-mini
XAI_API_URL=https://api.x.ai/v1/chat/completions
AI_DEMO_MODE=True
```

#### Demo Mode vs. Grok AI Mode
- **Demo Mode (`AI_DEMO_MODE=True` or empty `XAI_API_KEY`)**: Uses deterministic, evidence-based scoring and clearly labels every analysis report with a `DEMO MODE` badge.
- **Grok AI Mode (`AI_DEMO_MODE=False` + valid `XAI_API_KEY`)**: Calls the xAI Grok Chat Completions API and validates the structured JSON response. If an API error, credit/rate limit, or invalid response occurs, it safely falls back to Demo Mode.

### 5. Run Database Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Load Sample Job Data
```bash
python manage.py seed_jobs
```
All seeded listings are clearly labeled as **Sample Opportunity** records for academic demonstration.

### 7. Create an Administrator Account
```bash
python manage.py createsuperuser
```
*(Optional)* Create a local demo Job Seeker account interactively:
```bash
python manage.py create_demo_user --email demo.seeker@example.com
```

### 8. Start the Development Server
```bash
python manage.py runserver
```
Open your browser at `http://127.0.0.1:8000/`.

---

## Running Automated Tests

Verify all Django checks and unit/integration tests across every app:
```bash
python manage.py check
python manage.py test
```
