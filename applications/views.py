import json
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from applications.forms import JobApplicationForm
from applications.models import JobApplication
from jobs.models import Job


@login_required
def application_list_view(request):
    """Display tracked job applications, status filters, and Chart.js breakdown."""
    status_filter = (request.GET.get('status') or '').strip()
    applications_qs = JobApplication.objects.filter(user=request.user).select_related('job', 'resume')

    if status_filter:
        applications_qs = applications_qs.filter(status=status_filter)

    status_counts_raw = (
        JobApplication.objects.filter(user=request.user)
        .values('status')
        .annotate(total=Count('id'))
    )
    status_map = {item['status']: item['total'] for item in status_counts_raw}
    ordered_statuses = [choice[0] for choice in JobApplication.STATUS_CHOICES]
    chart_labels = ordered_statuses
    chart_values = [status_map.get(s, 0) for s in ordered_statuses]

    form = JobApplicationForm(request.user)

    return render(request, 'applications/list.html', {
        'applications': applications_qs,
        'status_choices': JobApplication.STATUS_CHOICES,
        'status_filter': status_filter,
        'status_map': status_map,
        'chart_labels_json': json.dumps(chart_labels),
        'chart_values_json': json.dumps(chart_values),
        'form': form,
    })


@login_required
def application_add_view(request):
    """Create a new tracked job application (optionally linked to a Job ID)."""
    linked_job = None
    job_id = request.GET.get('job_id') or request.POST.get('job_id')
    if job_id and str(job_id).isdigit():
        linked_job = Job.objects.filter(pk=int(job_id)).first()

    if request.method == 'POST':
        form = JobApplicationForm(request.user, request.POST)
        if form.is_valid():
            app = form.save(commit=False)
            app.user = request.user
            if linked_job:
                app.job = linked_job
                if not app.job_title:
                    app.job_title = linked_job.title
                if not app.company:
                    app.company = linked_job.company
            app.status_history = [{
                'status': app.status,
                'changed_at': timezone.now().strftime('%Y-%m-%d %H:%M UTC'),
                'note': 'Application created',
            }]
            app.save()
            messages.success(request, f'Application for "{app.job_title}" added to your tracker.')
            return redirect('applications:list')
        messages.error(request, 'Please correct the errors in the application form.')
    else:
        initial = {}
        if linked_job:
            initial = {
                'job_title': linked_job.title,
                'company': linked_job.company,
                'location': linked_job.location,
                'application_url': linked_job.application_url,
                'status': JobApplication.STATUS_SAVED,
            }
        form = JobApplicationForm(request.user, initial=initial)

    return render(request, 'applications/form.html', {
        'form': form,
        'linked_job': linked_job,
        'is_edit': False,
    })


@login_required
def application_update_view(request, pk):
    """Update status, dates, or notes on a user-owned application."""
    application = get_object_or_404(JobApplication, pk=pk, user=request.user)
    previous_status = application.status

    if request.method == 'POST':
        # Support quick status update from inline table/card form
        if request.POST.get('quick_status_only') == '1':
            new_status = request.POST.get('status')
            valid_statuses = dict(JobApplication.STATUS_CHOICES)
            if new_status in valid_statuses:
                application.status = new_status
                if new_status != previous_status:
                    history = list(application.status_history or [])
                    history.append({
                        'status': new_status,
                        'changed_at': timezone.now().strftime('%Y-%m-%d %H:%M UTC'),
                        'note': f'Updated from {previous_status} to {new_status}',
                    })
                    application.status_history = history
                application.save()
                messages.success(request, f'Status updated to "{new_status}".')
            else:
                messages.error(request, 'Invalid application status.')
            return redirect('applications:list')

        form = JobApplicationForm(request.user, request.POST, instance=application)
        if form.is_valid():
            updated_app = form.save(commit=False)
            if updated_app.status != previous_status:
                history = list(updated_app.status_history or [])
                history.append({
                    'status': updated_app.status,
                    'changed_at': timezone.now().strftime('%Y-%m-%d %H:%M UTC'),
                    'note': f'Status changed from {previous_status} to {updated_app.status}',
                })
                updated_app.status_history = history
            updated_app.save()
            messages.success(request, f'Application for "{updated_app.job_title}" updated.')
            return redirect('applications:list')
        messages.error(request, 'Please fix the errors below.')
    else:
        form = JobApplicationForm(request.user, instance=application)

    return render(request, 'applications/form.html', {
        'form': form,
        'application': application,
        'is_edit': True,
    })


@login_required
@require_POST
def application_delete_view(request, pk):
    """Delete a user-owned job application."""
    application = get_object_or_404(JobApplication, pk=pk, user=request.user)
    title = application.job_title
    application.delete()
    messages.success(request, f'Application "{title}" removed from tracker.')
    return redirect('applications:list')
