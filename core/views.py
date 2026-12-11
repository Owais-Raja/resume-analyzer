import json
from collections import Counter
from django.contrib import messages
from django.contrib.auth.models import User
from django.db.models import Avg, Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.models import UserProfile
from analyzer.models import ResumeAnalysis
from applications.models import JobApplication
from core.decorators import admin_required
from jobs.forms import JobAdminForm
from jobs.models import Job, JobMatch
from resumes.models import Resume


def landing_view(request):
    """Render the public SaaS landing page."""
    features = [
        {
            'icon': 'bi-cpu',
            'title': 'AI-Powered Resume Parsing',
            'description': 'Automatically extract contact details, skills, experience, education, and projects from PDF and DOCX resumes.',
        },
        {
            'icon': 'bi-speedometer2',
            'title': 'ATS Compatibility Scoring',
            'description': 'Receive an estimated 0-100 compatibility score across skills, keywords, experience, projects, and formatting.',
        },
        {
            'icon': 'bi-diagram-3',
            'title': 'Skill Gap & Keyword Insights',
            'description': 'Spot missing technical and soft skills tailored to your target role before submitting an application.',
        },
        {
            'icon': 'bi-briefcase',
            'title': 'Smart Job Matching',
            'description': 'Compare your resume profile against curated job listings with transparent match breakdowns.',
        },
        {
            'icon': 'bi-kanban',
            'title': 'Application Status Tracker',
            'description': 'Track every role from Saved to Applied, Interview Scheduled, and Selected with timeline notes.',
        },
        {
            'icon': 'bi-file-earmark-pdf',
            'title': 'Version Compare & PDF Export',
            'description': 'Measure score improvements across resume iterations and download polished PDF reports.',
        },
    ]

    steps = [
        {
            'num': '01',
            'title': 'Upload Your Resume',
            'description': 'Drag and drop a PDF or DOCX resume (up to 5 MB). Our parser extracts real sections without inventing data.',
        },
        {
            'num': '02',
            'title': 'Run AI Analysis',
            'description': 'Pick your target role and let xAI Grok (or deterministic Demo Mode) evaluate ATS compatibility and skill gaps.',
        },
        {
            'num': '03',
            'title': 'Match & Track Jobs',
            'description': 'Discover top-matching opportunities, refine weak areas, and track your applications in one dashboard.',
        },
    ]

    faqs = [
        {
            'q': 'Is the ATS score an official score from a specific ATS vendor?',
            'a': 'No. The 0-100 ATS compatibility score is an educational estimate based on skills relevance, keyword optimization, section completeness, and readability.',
        },
        {
            'q': 'What happens if I do not configure an xAI Grok API key?',
            'a': 'The platform automatically runs in an explicitly labeled Demo Mode using deterministic rule-based resume scoring so you can test every feature locally.',
        },
        {
            'q': 'Does the AI invent missing skills or experience?',
            'a': 'Never. Our prompts and validation strictly separate existing qualifications found in your document from recommended skills to learn or highlight.',
        },
        {
            'q': 'What resume formats are supported?',
            'a': 'Text-based PDF and DOCX files up to 5 MB are supported. Scanned image-only PDFs are detected and flagged with an OCR notice.',
        },
    ]

    return render(request, 'landing.html', {
        'features': features,
        'steps': steps,
        'faqs': faqs,
    })


@admin_required
def admin_dashboard_view(request):
    """Custom Admin Overview dashboard with platform-wide statistics."""
    total_users = User.objects.count()
    total_resumes = Resume.objects.count()
    total_analyses = ResumeAnalysis.objects.count()
    total_jobs = Job.objects.count()
    total_applications = JobApplication.objects.count()

    avg_ats = ResumeAnalysis.objects.aggregate(avg=Avg('ats_score'))['avg']
    avg_ats_score = round(avg_ats) if avg_ats is not None else 0

    app_stats = dict(
        JobApplication.objects.values_list('status').annotate(total=Count('id'))
    )
    recent_users = User.objects.select_related('profile').order_by('-date_joined')[:6]
    recent_analyses = ResumeAnalysis.objects.select_related('user', 'resume').order_by('-created_at')[:6]

    return render(request, 'admin_panel/dashboard.html', {
        'total_users': total_users,
        'total_resumes': total_resumes,
        'total_analyses': total_analyses,
        'total_jobs': total_jobs,
        'total_applications': total_applications,
        'avg_ats_score': avg_ats_score,
        'app_stats': app_stats,
        'recent_users': recent_users,
        'recent_analyses': recent_analyses,
    })


@admin_required
def admin_users_view(request):
    """Admin user directory with search, profile inspection, and active/role toggle."""
    q = (request.GET.get('q') or '').strip()
    users_qs = User.objects.select_related('profile').order_by('-date_joined')
    if q:
        users_qs = users_qs.filter(
            Q(username__icontains=q)
            | Q(email__icontains=q)
            | Q(profile__full_name__icontains=q)
        )

    return render(request, 'admin_panel/users.html', {
        'users_list': users_qs,
        'q': q,
    })


@admin_required
@require_POST
def admin_user_toggle_active_view(request, user_id):
    """Enable or disable a non-superuser account from the admin panel."""
    target = get_object_or_404(User, pk=user_id)
    if target == request.user:
        messages.error(request, 'You cannot deactivate your own currently logged-in account.')
    elif target.is_superuser:
        messages.error(request, 'Superuser accounts cannot be deactivated here.')
    else:
        target.is_active = not target.is_active
        target.save(update_fields=['is_active'])
        state = 'activated' if target.is_active else 'deactivated'
        messages.success(request, f'Account "{target.username}" has been {state}.')
    return redirect('core:admin_users')


@admin_required
def admin_jobs_view(request):
    """Admin job management: list, create, edit, and delete jobs."""
    edit_id = request.GET.get('edit')
    editing_job = get_object_or_404(Job, pk=edit_id) if edit_id and edit_id.isdigit() else None

    if request.method == 'POST':
        target_id = request.POST.get('job_id')
        instance = get_object_or_404(Job, pk=target_id) if target_id and target_id.isdigit() else None
        form = JobAdminForm(request.POST, instance=instance)
        if form.is_valid():
            job = form.save(commit=False)
            if not job.posted_by_id:
                job.posted_by = request.user
            job.save()
            action_word = 'updated' if instance else 'created'
            messages.success(request, f'Job "{job.title}" {action_word} successfully.')
            return redirect('core:admin_jobs')
        messages.error(request, 'Please correct the errors in the job form.')
    else:
        form = JobAdminForm(instance=editing_job)

    jobs_list = Job.objects.order_by('-created_at')
    return render(request, 'admin_panel/jobs.html', {
        'jobs_list': jobs_list,
        'form': form,
        'editing_job': editing_job,
    })


@admin_required
@require_POST
def admin_job_delete_view(request, job_id):
    """Delete a job listing from the admin panel."""
    job = get_object_or_404(Job, pk=job_id)
    title = job.title
    job.delete()
    messages.success(request, f'Job "{title}" has been deleted.')
    return redirect('core:admin_jobs')


@admin_required
def admin_analytics_view(request):
    """Platform-wide analytics: popular roles, common skills, match & application stats."""
    role_counts = list(
        ResumeAnalysis.objects.values('target_role')
        .annotate(total=Count('id'), avg_score=Avg('ats_score'))
        .order_by('-total')[:10]
    )

    skill_counter = Counter()
    for resume in Resume.objects.only('parsed_data'):
        if isinstance(resume.parsed_data, dict):
            for skill in resume.parsed_data.get('skills', []):
                skill_counter[str(skill)] += 1
    top_skills = skill_counter.most_common(12)

    app_counts = list(
        JobApplication.objects.values('status').annotate(total=Count('id')).order_by('-total')
    )
    avg_match = JobMatch.objects.aggregate(avg=Avg('match_score'))['avg']
    avg_match_score = round(avg_match) if avg_match is not None else 0

    return render(request, 'admin_panel/analytics.html', {
        'role_counts': role_counts,
        'top_skills': top_skills,
        'app_counts': app_counts,
        'avg_match_score': avg_match_score,
        'total_matches': JobMatch.objects.count(),
        'total_users': User.objects.count(),
        'total_analyses': ResumeAnalysis.objects.count(),
        'role_labels_json': json.dumps([r['target_role'] for r in role_counts]),
        'role_values_json': json.dumps([r['total'] for r in role_counts]),
        'skill_labels_json': json.dumps([s[0] for s in top_skills]),
        'skill_values_json': json.dumps([s[1] for s in top_skills]),
    })


def error_403(request, exception=None):
    return render(request, 'errors/403.html', status=403)


def error_404(request, exception=None):
    return render(request, 'errors/404.html', status=404)


def error_500(request):
    return render(request, 'errors/500.html', status=500)
