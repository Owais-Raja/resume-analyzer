import json
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count
from django.shortcuts import render

from analyzer.models import ResumeAnalysis
from applications.models import JobApplication
from jobs.models import JobMatch
from resumes.models import Resume


@login_required
def dashboard_index_view(request):
    """Personalized user dashboard backed by live database metrics and Chart.js data."""
    resumes_qs = Resume.objects.filter(user=request.user)
    analyses_qs = ResumeAnalysis.objects.filter(user=request.user).select_related('resume')
    matches_qs = JobMatch.objects.filter(user=request.user).select_related('job', 'resume')
    applications_qs = JobApplication.objects.filter(user=request.user).select_related('job')

    total_resumes = resumes_qs.count()
    avg_ats_agg = analyses_qs.aggregate(avg_score=Avg('ats_score'))
    avg_ats_score = round(avg_ats_agg['avg_score']) if avg_ats_agg['avg_score'] is not None else 0
    total_jobs_matched = matches_qs.count()
    total_applications = applications_qs.count()

    recent_analyses = analyses_qs.order_by('-created_at')[:5]
    latest_matches = matches_qs.order_by('-match_score', '-updated_at')[:5]
    recent_applications = applications_qs.order_by('-updated_at')[:5]

    # Chart 1: ATS Score History (chronological up to last 8 analyses)
    history_items = list(analyses_qs.order_by('created_at')[:8])
    ats_labels = [f'v{a.resume.version} ({a.target_role[:12]})' for a in history_items]
    ats_values = [a.ats_score for a in history_items]

    # Chart 2: Application Status Distribution
    status_counts = dict(
        applications_qs.values_list('status').annotate(total=Count('id'))
    )
    ordered_statuses = [c[0] for c in JobApplication.STATUS_CHOICES]
    app_labels = ordered_statuses
    app_values = [status_counts.get(s, 0) for s in ordered_statuses]

    # Chart 3: Top Job Match Scores
    top_matches = list(matches_qs.order_by('-match_score')[:6])
    match_labels = [m.job.title[:22] for m in top_matches]
    match_values = [m.match_score for m in top_matches]

    # Recommended dynamic next actions
    recommended_actions = []
    if total_resumes == 0:
        recommended_actions.append({
            'title': 'Upload Your First Resume',
            'desc': 'Upload a PDF or DOCX resume to unlock AI ATS scoring and job matching.',
            'url_name': 'resumes:upload',
            'btn_label': 'Upload Resume',
            'icon': 'bi-cloud-arrow-up',
        })
    elif not analyses_qs.exists():
        recommended_actions.append({
            'title': 'Run Your First ATS Analysis',
            'desc': 'Select your uploaded resume and target role to receive detailed feedback.',
            'url_name': 'analyzer:index',
            'btn_label': 'Start Analysis',
            'icon': 'bi-cpu',
        })
    if total_resumes > 0 and total_jobs_matched == 0:
        recommended_actions.append({
            'title': 'Discover Matching Jobs',
            'desc': 'Run the Job Matcher to rank open roles by skill and keyword compatibility.',
            'url_name': 'jobs:match',
            'btn_label': 'Match Jobs',
            'icon': 'bi-magic',
        })
    if analyses_qs.exists() and avg_ats_score < 75:
        recommended_actions.append({
            'title': 'Boost Your ATS Compatibility',
            'desc': 'Review missing skills and upload a refined resume version to improve your score.',
            'url_name': 'analyzer:history',
            'btn_label': 'View Reports',
            'icon': 'bi-graph-up-arrow',
        })
    if not recommended_actions:
        recommended_actions.append({
            'title': 'Track Your Active Applications',
            'desc': 'Keep interview dates and status notes up to date in your application tracker.',
            'url_name': 'applications:list',
            'btn_label': 'Open Tracker',
            'icon': 'bi-kanban',
        })

    return render(request, 'dashboard/index.html', {
        'total_resumes': total_resumes,
        'avg_ats_score': avg_ats_score,
        'total_jobs_matched': total_jobs_matched,
        'total_applications': total_applications,
        'recent_analyses': recent_analyses,
        'latest_matches': latest_matches,
        'recent_applications': recent_applications,
        'recommended_actions': recommended_actions,
        'ats_labels_json': json.dumps(ats_labels),
        'ats_values_json': json.dumps(ats_values),
        'app_labels_json': json.dumps(app_labels),
        'app_values_json': json.dumps(app_values),
        'match_labels_json': json.dumps(match_labels),
        'match_values_json': json.dumps(match_values),
    })
