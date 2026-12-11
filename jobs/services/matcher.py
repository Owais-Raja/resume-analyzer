import re


STOP_WORDS = {
    'and', 'the', 'for', 'with', 'that', 'this', 'from', 'your', 'will', 'have',
    'are', 'you', 'our', 'work', 'team', 'using', 'into', 'such', 'able', 'build',
    'experience', 'years', 'role', 'job', 'seeking', 'looking', 'strong', 'good',
}


def _tokenize(text):
    words = re.findall(r'[A-Za-z][A-Za-z0-9+#.-]{1,}', (text or '').lower())
    return {w for w in words if w not in STOP_WORDS and len(w) >= 2}


def compute_job_match(resume, job, user_profile=None):
    """
    Compute compatibility score (0-100) between a Resume and a Job listing.
    Returns dict with match_score, matched_skills, missing_skills,
    relevant_experience, improvement_suggestions, and score_breakdown.
    """
    text = (resume.extracted_text or '').strip()
    text_lower = text.lower()
    parsed = resume.parsed_data if isinstance(resume.parsed_data, dict) else {}
    resume_skills = [str(s).strip() for s in (parsed.get('skills') or []) if str(s).strip()]
    resume_skills_lower = {s.lower() for s in resume_skills}

    req_skills = [str(s).strip() for s in (job.required_skills or []) if str(s).strip()]
    matched_skills = []
    missing_skills = []

    for skill in req_skills:
        pattern = rf'(?<![A-Za-z0-9]){re.escape(skill)}(?![A-Za-z0-9])'
        if skill.lower() in resume_skills_lower or re.search(pattern, text, re.IGNORECASE):
            matched_skills.append(skill)
        else:
            missing_skills.append(skill)

    # 1. Technical skill similarity (50%)
    if req_skills:
        skill_score = round((len(matched_skills) / len(req_skills)) * 100)
    else:
        skill_score = 60

    # 2. Keyword similarity (20%)
    resume_tokens = _tokenize(text)
    job_tokens = _tokenize(f'{job.title} {job.description} {" ".join(req_skills)}')
    if job_tokens:
        overlap = len(resume_tokens & job_tokens)
        keyword_score = min(100, round((overlap / min(len(job_tokens), 25)) * 100))
    else:
        keyword_score = 50

    # 3. Experience relevance (15%)
    exp_lines = parsed.get('work_experience') or []
    years_found = [int(y) for y in re.findall(r'(\d+)\+?\s*years?', text_lower)]
    max_years = max(years_found) if years_found else (1 if exp_lines else 0)
    req_years = job.experience_years_min or 0
    if req_years == 0:
        exp_score = 90 if (exp_lines or parsed.get('projects')) else 70
    elif max_years >= req_years:
        exp_score = 95
    elif max_years > 0:
        exp_score = max(45, round((max_years / req_years) * 90))
    else:
        exp_score = 40 if parsed.get('projects') else 25

    # 4. Role relevance (10%)
    title_tokens = _tokenize(job.title)
    title_hits = sum(1 for tok in title_tokens if tok in text_lower)
    role_score = min(100, round((title_hits / max(1, len(title_tokens))) * 100))
    if user_profile and user_profile.preferred_role:
        pref_tokens = _tokenize(user_profile.preferred_role)
        if pref_tokens & title_tokens:
            role_score = max(role_score, 85)

    # 5. Education relevance (5%)
    edu_lines = parsed.get('education') or []
    if edu_lines or re.search(r'\b(bachelor|master|b\.?s\.?|b\.?tech|degree|computer science|engineering|design)\b', text_lower):
        edu_score = 90
    else:
        edu_score = 50

    overall_score = round(
        skill_score * 0.50
        + keyword_score * 0.20
        + exp_score * 0.15
        + role_score * 0.10
        + edu_score * 0.05
    )
    overall_score = max(0, min(100, overall_score))

    if exp_lines:
        relevant_experience = '; '.join(exp_lines[:2])
    elif parsed.get('projects'):
        relevant_experience = 'Project experience detected: ' + '; '.join(parsed['projects'][:2])
    else:
        relevant_experience = 'No explicit work experience bullets extracted; evaluated via overall skill and keyword alignment.'

    suggestions = []
    if missing_skills:
        suggestions.append(
            f'Build or highlight hands-on work with {", ".join(missing_skills[:4])} to strengthen alignment for {job.title}.'
        )
    if keyword_score < 65:
        suggestions.append('Tailor your summary and project bullets with terminology from the job description.')
    if exp_score < 70:
        suggestions.append('Emphasize internships, capstone projects, or measurable results relevant to this role.')
    if not suggestions:
        suggestions.append('Strong match! Review your application notes and tailor your cover message before applying.')

    return {
        'match_score': overall_score,
        'matched_skills': matched_skills,
        'missing_skills': missing_skills,
        'relevant_experience': relevant_experience[:500],
        'improvement_suggestions': suggestions,
        'score_breakdown': {
            'skills': skill_score,
            'keywords': keyword_score,
            'experience': exp_score,
            'role': role_score,
            'education': edu_score,
        },
    }
