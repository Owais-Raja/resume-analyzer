from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from applications.models import JobApplication
from jobs.forms import JobMatchPreferenceForm
from jobs.models import Job, JobMatch
from jobs.services.matcher import compute_job_match
from resumes.models import Resume


@login_required
def job_list_view(request):
    """Browse active job listings with search and filters."""
    jobs_qs = Job.objects.filter(is_active=True).order_by('-created_at')

    q = (request.GET.get('q') or '').strip()
    location = (request.GET.get('location') or '').strip()
    work_mode = (request.GET.get('work_mode') or '').strip()
    experience = (request.GET.get('experience') or '').strip()
    min_salary = (request.GET.get('min_salary') or '').strip()

    if q:
        jobs_qs = jobs_qs.filter(
            Q(title__icontains=q) | Q(company__icontains=q) | Q(description__icontains=q)
        )
    if location:
        jobs_qs = jobs_qs.filter(location__icontains=location)
    if work_mode:
        jobs_qs = jobs_qs.filter(work_mode=work_mode)
    if experience:
        if experience == 'entry':
            jobs_qs = jobs_qs.filter(experience_years_min__lte=1)
        elif experience == 'mid':
            jobs_qs = jobs_qs.filter(experience_years_min__gte=2, experience_years_min__lte=4)
        elif experience == 'senior':
            jobs_qs = jobs_qs.filter(experience_years_min__gte=5)
    if min_salary.isdigit():
        jobs_qs = jobs_qs.filter(salary_min__gte=int(min_salary))

    # Attach latest match score for current user if computed
    user_matches = {
        m.job_id: m
        for m in JobMatch.objects.filter(user=request.user).order_by('match_score')
    }

    job_items = []
    for job in jobs_qs:
        job_items.append({
            'job': job,
            'match': user_matches.get(job.id),
        })

    return render(request, 'jobs/list.html', {
        'job_items': job_items,
        'filters': {
            'q': q,
            'location': location,
            'work_mode': work_mode,
            'experience': experience,
            'min_salary': min_salary,
        },
        'work_mode_choices': Job.WORK_MODE_CHOICES,
    })


@login_required
def job_detail_view(request, pk):
    """Show job details and computed compatibility with user's latest resume."""
    job = get_object_or_404(Job, pk=pk, is_active=True)
    user_resumes = Resume.objects.filter(user=request.user).order_by('-uploaded_at')
    latest_resume = user_resumes.first()

    match = None
    if latest_resume and not latest_resume.is_scanned and latest_resume.extracted_text:
        result = compute_job_match(latest_resume, job, getattr(request.user, 'profile', None))
        match, _ = JobMatch.objects.update_or_create(
            resume=latest_resume,
            job=job,
            defaults={
                'user': request.user,
                'match_score': result['match_score'],
                'matched_skills': result['matched_skills'],
                'missing_skills': result['missing_skills'],
                'relevant_experience': result['relevant_experience'],
                'improvement_suggestions': result['improvement_suggestions'],
                'score_breakdown': result['score_breakdown'],
            },
        )

    existing_application = JobApplication.objects.filter(user=request.user, job=job).first()

    return render(request, 'jobs/detail.html', {
        'job': job,
        'match': match,
        'latest_resume': latest_resume,
        'existing_application': existing_application,
    })


@login_required
def job_match_view(request):
    """Run personalized resume-to-job matching against filtered jobs."""
    profile = getattr(request.user, 'profile', None)
    user_resumes = Resume.objects.filter(user=request.user).order_by('-uploaded_at')

    initial = {}
    if user_resumes.exists():
        initial['resume'] = user_resumes.first().pk
    if profile:
        if profile.preferred_role:
            initial['preferred_role'] = profile.preferred_role
        if profile.preferred_location:
            initial['location'] = profile.preferred_location
        if profile.work_mode_preference and profile.work_mode_preference != 'Any':
            initial['work_mode'] = profile.work_mode_preference

    form = JobMatchPreferenceForm(request.user, initial=initial)
    selected_resume = None
    matches = []

    if request.method == 'POST':
        form = JobMatchPreferenceForm(request.user, request.POST)
        if form.is_valid():
            selected_resume = form.cleaned_data['resume']
            if selected_resume.is_scanned or not (selected_resume.extracted_text or '').strip():
                messages.warning(
                    request,
                    'The selected resume has no extracted text (or is a scanned PDF requiring OCR). '
                    'Please upload a text-based PDF or DOCX first.',
                )
            else:
                jobs_qs = Job.objects.filter(is_active=True)
                pref_role = (form.cleaned_data.get('preferred_role') or '').strip()
                location = (form.cleaned_data.get('location') or '').strip()
                exp_level = (form.cleaned_data.get('experience_level') or '').strip()
                work_mode = (form.cleaned_data.get('work_mode') or '').strip()
                min_salary = form.cleaned_data.get('min_salary')

                if pref_role:
                    jobs_qs = jobs_qs.filter(
                        Q(title__icontains=pref_role) | Q(description__icontains=pref_role)
                    )
                if location:
                    jobs_qs = jobs_qs.filter(location__icontains=location)
                if exp_level.isdigit():
                    jobs_qs = jobs_qs.filter(experience_years_min__lte=int(exp_level) + 2)
                if work_mode:
                    jobs_qs = jobs_qs.filter(work_mode=work_mode)
                if min_salary:
                    jobs_qs = jobs_qs.filter(salary_min__gte=min_salary)

                if not jobs_qs.exists():
                    # Broaden to all active jobs if strict filters matched zero listings
                    messages.info(request, 'No exact filter matches found; showing top matches across all active listings.')
                    jobs_qs = Job.objects.filter(is_active=True)

                for job in jobs_qs:
                    result = compute_job_match(selected_resume, job, profile)
                    match_obj, _ = JobMatch.objects.update_or_create(
                        resume=selected_resume,
                        job=job,
                        defaults={
                            'user': request.user,
                            'match_score': result['match_score'],
                            'matched_skills': result['matched_skills'],
                            'missing_skills': result['missing_skills'],
                            'relevant_experience': result['relevant_experience'],
                            'improvement_suggestions': result['improvement_suggestions'],
                            'score_breakdown': result['score_breakdown'],
                        },
                    )
                    matches.append(match_obj)

                matches.sort(key=lambda m: m.match_score, reverse=True)
                messages.success(request, f'Evaluated {len(matches)} job opportunities for "{selected_resume.title}".')
    else:
        # Show previously computed matches if available
        matches = list(
            JobMatch.objects.filter(user=request.user).select_related('job', 'resume').order_by('-match_score')[:15]
        )

    return render(request, 'jobs/match.html', {
        'form': form,
        'selected_resume': selected_resume,
        'matches': matches,
        'has_resumes': user_resumes.exists(),
    })


@login_required
def job_recommended_view(request):
    """Display top recommended job matches for the user."""
    matches = JobMatch.objects.filter(user=request.user).select_related('job', 'resume').order_by('-match_score')[:20]
    if not matches.exists():
        # Auto-generate matches if user already has a readable resume
        latest_resume = Resume.objects.filter(user=request.user, is_scanned=False).exclude(extracted_text='').first()
        if latest_resume:
            profile = getattr(request.user, 'profile', None)
            for job in Job.objects.filter(is_active=True):
                result = compute_job_match(latest_resume, job, profile)
                JobMatch.objects.update_or_create(
                    resume=latest_resume,
                    job=job,
                    defaults={
                        'user': request.user,
                        'match_score': result['match_score'],
                        'matched_skills': result['matched_skills'],
                        'missing_skills': result['missing_skills'],
                        'relevant_experience': result['relevant_experience'],
                        'improvement_suggestions': result['improvement_suggestions'],
                        'score_breakdown': result['score_breakdown'],
                    },
                )
            matches = JobMatch.objects.filter(user=request.user).select_related('job', 'resume').order_by('-match_score')[:20]

    return render(request, 'jobs/recommended.html', {'matches': matches})
