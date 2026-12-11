import os
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from resumes.forms import ResumeRenameForm, ResumeUploadForm
from resumes.models import Resume
from resumes.services.extractor import extract_text_from_file, parse_resume_text


@login_required
def resume_list_view(request):
    """Display all resumes owned by the authenticated user."""
    resumes = Resume.objects.filter(user=request.user).prefetch_related('analyses').order_by('-uploaded_at')
    return render(request, 'resumes/list.html', {'resumes': resumes})


@login_required
def resume_upload_view(request):
    """Upload a PDF/DOCX resume, extract text, and parse structured fields."""
    if request.method == 'POST':
        form = ResumeUploadForm(request.POST, request.FILES)
        if form.is_valid():
            uploaded_file = form.cleaned_data['file']
            ext = os.path.splitext(uploaded_file.name)[1].lower().lstrip('.')
            existing_count = Resume.objects.filter(user=request.user).count()

            resume = form.save(commit=False)
            resume.user = request.user
            resume.original_filename = uploaded_file.name
            resume.file_type = ext
            resume.file_size = uploaded_file.size
            resume.version = existing_count + 1
            if not resume.title:
                resume.title = os.path.splitext(uploaded_file.name)[0][:200]
            resume.save()

            # Extract text & parse fields from saved file
            extraction = extract_text_from_file(resume.file.path, resume.file_type)
            parsed = parse_resume_text(
                extraction['text'],
                is_scanned=extraction['is_scanned'],
                warning=extraction['warning'],
            )
            resume.extracted_text = extraction['text']
            resume.parsed_data = parsed
            resume.is_scanned = extraction['is_scanned']
            resume.save(update_fields=['extracted_text', 'parsed_data', 'is_scanned', 'updated_at'])

            if extraction['is_scanned']:
                messages.warning(
                    request,
                    extraction['warning'] + ' Please upload a text-based PDF or DOCX for full AI analysis.',
                )
            elif extraction['warning']:
                messages.warning(request, extraction['warning'])
            else:
                messages.success(request, f'Resume "{resume.title}" (v{resume.version}) uploaded and parsed successfully!')

            return redirect('resumes:detail', pk=resume.pk)
        messages.error(request, 'Upload failed. Please check the file requirements and try again.')
    else:
        form = ResumeUploadForm()

    return render(request, 'resumes/upload.html', {'form': form})


@login_required
def resume_detail_view(request, pk):
    """Display parsed resume fields, extracted text, and analysis history for one resume."""
    resume = get_object_or_404(Resume, pk=pk, user=request.user)
    analyses = resume.analyses.order_by('-created_at')
    rename_form = ResumeRenameForm(instance=resume)
    return render(request, 'resumes/detail.html', {
        'resume': resume,
        'analyses': analyses,
        'rename_form': rename_form,
    })


@login_required
@require_POST
def resume_rename_view(request, pk):
    """Rename a user-owned resume."""
    resume = get_object_or_404(Resume, pk=pk, user=request.user)
    form = ResumeRenameForm(request.POST, instance=resume)
    if form.is_valid():
        form.save()
        messages.success(request, f'Resume renamed to "{resume.title}".')
    else:
        messages.error(request, 'Could not rename resume. Please provide a valid title.')
    return redirect('resumes:detail', pk=resume.pk)


@login_required
@require_POST
def resume_delete_view(request, pk):
    """Delete a user-owned resume and its stored file."""
    resume = get_object_or_404(Resume, pk=pk, user=request.user)
    title = resume.title
    if resume.file:
        resume.file.delete(save=False)
    resume.delete()
    messages.success(request, f'Resume "{title}" has been deleted.')
    return redirect('resumes:list')


@login_required
def resume_download_view(request, pk):
    """Serve a user-owned resume file safely with ownership check."""
    resume = get_object_or_404(Resume, pk=pk, user=request.user)
    if not resume.file or not os.path.exists(resume.file.path):
        raise Http404('Resume file could not be found on disk.')
    download_name = resume.original_filename or os.path.basename(resume.file.name)
    return FileResponse(open(resume.file.path, 'rb'), as_attachment=True, filename=download_name)
