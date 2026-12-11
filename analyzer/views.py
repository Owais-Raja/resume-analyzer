from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from analyzer.forms import ResumeAnalyzeForm
from analyzer.models import ResumeAnalysis
from analyzer.services.ai_service import analyze_resume_with_ai
from analyzer.services.pdf_report import generate_analysis_pdf
from resumes.models import Resume


@login_required
def analyzer_index_view(request):
    """Select a resume and target role to run an AI/Demo ATS analysis."""
    initial = {}
    preselect_resume = request.GET.get('resume')
    if preselect_resume:
        initial['resume'] = preselect_resume

    form = ResumeAnalyzeForm(request.user, initial=initial)

    if request.method == 'POST':
        form = ResumeAnalyzeForm(request.user, request.POST)
        if form.is_valid():
            resume = form.cleaned_data['resume']
            target_role = form.cleaned_data['target_role']
            return _execute_analysis(request, resume, target_role)
        messages.error(request, 'Please select both a valid resume and a target job role.')

    recent_analyses = ResumeAnalysis.objects.filter(user=request.user).select_related('resume')[:5]
    return render(request, 'analyzer/index.html', {
        'form': form,
        'recent_analyses': recent_analyses,
    })


@login_required
def analyzer_start_view(request, resume_id):
    """Quick-start analysis view for a specific resume ID."""
    resume = get_object_or_404(Resume, pk=resume_id, user=request.user)
    if request.method == 'POST':
        target_role = request.POST.get('target_role')
        valid_roles = dict(ResumeAnalysis.TARGET_ROLE_CHOICES)
        if target_role not in valid_roles:
            messages.error(request, 'Please choose a valid target job role.')
            return redirect('analyzer:start', resume_id=resume.pk)
        return _execute_analysis(request, resume, target_role)

    preferred_role = getattr(getattr(request.user, 'profile', None), 'preferred_role', '')
    valid_roles = [choice[0] for choice in ResumeAnalysis.TARGET_ROLE_CHOICES]
    default_role = preferred_role if preferred_role in valid_roles else valid_roles[0]
    return render(request, 'analyzer/start.html', {
        'resume': resume,
        'role_choices': ResumeAnalysis.TARGET_ROLE_CHOICES,
        'default_role': default_role,
    })


def _execute_analysis(request, resume, target_role):
    if resume.is_scanned or not (resume.extracted_text or '').strip():
        messages.error(
            request,
            'This resume has no extractable text (or is a scanned PDF requiring OCR). '
            'Please upload a text-based PDF or DOCX file first.',
        )
        return redirect('resumes:detail', pk=resume.pk)

    report, status_msg = analyze_resume_with_ai(
        resume.extracted_text,
        resume.parsed_data,
        target_role,
    )

    analysis = ResumeAnalysis.objects.create(
        user=request.user,
        resume=resume,
        target_role=target_role,
        ats_score=report['ats_score'],
        section_scores=report['section_scores'],
        matched_skills=report['matched_skills'],
        missing_skills=report['missing_skills'],
        recommended_skills=report['recommended_skills'],
        technical_skills=report['technical_skills'],
        soft_skills=report['soft_skills'],
        keywords=report['keywords'],
        suggestions=report['suggestions'],
        strengths=report['strengths'],
        weaknesses=report['weaknesses'],
        summary=report['summary'],
        complete_report=report,
        analysis_mode=report['analysis_mode'],
    )
    messages.success(request, status_msg)
    return redirect('analyzer:report', pk=analysis.pk)


@login_required
def analyzer_report_view(request, pk):
    """Display tabbed detailed ATS & AI Resume Analysis report."""
    analysis = get_object_or_404(
        ResumeAnalysis.objects.select_related('resume'),
        pk=pk,
        user=request.user,
    )
    stroke_circumference = 339.292  # 2 * pi * 54
    stroke_dashoffset = round(stroke_circumference * (1 - analysis.ats_score / 100), 2)
    return render(request, 'analyzer/report.html', {
        'analysis': analysis,
        'resume': analysis.resume,
        'parsed': analysis.resume.parsed_data or {},
        'stroke_dashoffset': stroke_dashoffset,
    })


@login_required
def analyzer_report_pdf_view(request, pk):
    """Download the analysis report as a generated PDF."""
    analysis = get_object_or_404(
        ResumeAnalysis.objects.select_related('resume'),
        pk=pk,
        user=request.user,
    )
    pdf_buffer = generate_analysis_pdf(analysis)
    filename = f'resume_analysis_{analysis.pk}_v{analysis.resume.version}.pdf'
    response = HttpResponse(pdf_buffer.getvalue(), content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response


@login_required
def analyzer_history_view(request):
    """List all saved resume analysis reports for the user."""
    analyses = ResumeAnalysis.objects.filter(user=request.user).select_related('resume').order_by('-created_at')
    return render(request, 'analyzer/history.html', {'analyses': analyses})


@login_required
def analyzer_compare_view(request):
    """Compare two resume analysis reports side-by-side."""
    analyses = list(
        ResumeAnalysis.objects.filter(user=request.user).select_related('resume').order_by('-created_at')
    )
    left_id = request.GET.get('left')
    right_id = request.GET.get('right')

    left_report = None
    right_report = None
    comparison = None

    if left_id and right_id:
        left_report = get_object_or_404(ResumeAnalysis, pk=left_id, user=request.user)
        right_report = get_object_or_404(ResumeAnalysis, pk=right_id, user=request.user)
    elif len(analyses) >= 2:
        right_report = analyses[0]
        left_report = analyses[1]

    if left_report and right_report:
        left_skills = {s.lower(): s for s in (left_report.matched_skills or [])}
        right_skills = {s.lower(): s for s in (right_report.matched_skills or [])}
        new_skills = [v for k, v in right_skills.items() if k not in left_skills]

        left_kw = {k.lower(): k for k in ((left_report.keywords or {}).get('found') or [])}
        right_kw = {k.lower(): k for k in ((right_report.keywords or {}).get('found') or [])}
        new_keywords = [v for k, v in right_kw.items() if k not in left_kw]

        comparison = {
            'previous_score': left_report.ats_score,
            'current_score': right_report.ats_score,
            'score_delta': right_report.ats_score - left_report.ats_score,
            'new_skills': new_skills,
            'new_keywords': new_keywords,
            'remaining_gaps': right_report.missing_skills or [],
        }

    return render(request, 'analyzer/compare.html', {
        'analyses': analyses,
        'left_report': left_report,
        'right_report': right_report,
        'comparison': comparison,
    })
