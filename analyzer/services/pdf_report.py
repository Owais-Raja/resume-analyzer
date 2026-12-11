from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def generate_analysis_pdf(analysis):
    """Generate a formatted PDF summary report for a ResumeAnalysis instance."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=44,
        leftMargin=44,
        topMargin=44,
        bottomMargin=44,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'ReportTitle',
        parent=styles['Heading1'],
        fontSize=18,
        textColor=colors.HexColor('#0f172a'),
        spaceAfter=6,
    )
    subtitle_style = ParagraphStyle(
        'ReportSub',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.HexColor('#475569'),
        spaceAfter=14,
    )
    section_style = ParagraphStyle(
        'SectionHeading',
        parent=styles['Heading2'],
        fontSize=13,
        textColor=colors.HexColor('#4f46e5'),
        spaceBefore=12,
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#1e293b'),
    )

    elements = [
        Paragraph('AI Resume Analyzer &amp; Job Matcher - Analysis Report', title_style),
        Paragraph(
            f'Resume: <b>{analysis.resume.title}</b> (v{analysis.resume.version}) &nbsp;|&nbsp; '
            f'Target Role: <b>{analysis.target_role}</b> &nbsp;|&nbsp; '
            f'Mode: <b>{analysis.get_analysis_mode_display()}</b>',
            subtitle_style,
        ),
        Paragraph(f'<b>Estimated ATS Compatibility Score: {analysis.ats_score} / 100</b>', section_style),
        Paragraph(
            'Note: This is an estimated compatibility indicator, not an official score from a commercial ATS vendor.',
            subtitle_style,
        ),
        Paragraph('Executive Summary', section_style),
        Paragraph(analysis.summary or 'No summary available.', body_style),
        Spacer(1, 10),
        Paragraph('Section-wise Scores', section_style),
    ]

    sec_scores = analysis.section_scores or {}
    table_data = [['Section', 'Score (/100)']]
    for key in ('skills', 'experience', 'education', 'projects', 'keywords', 'formatting'):
        table_data.append([key.title(), str(sec_scores.get(key, 0))])

    table = Table(table_data, colWidths=[260, 140])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4f46e5')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8fafc')]),
        ('PADDING', (0, 0), (-1, -1), 7),
    ]))
    elements.append(table)

    def _add_list_section(heading, items):
        elements.append(Paragraph(heading, section_style))
        if not items:
            elements.append(Paragraph('None listed.', body_style))
        elif isinstance(items, list):
            for item in items:
                elements.append(Paragraph(f'&bull; {item}', body_style))

    _add_list_section('Matched Skills', analysis.matched_skills)
    _add_list_section('Missing / Recommended Skills', analysis.missing_skills)
    _add_list_section('Actionable Improvement Suggestions', analysis.suggestions)
    _add_list_section('Strengths', analysis.strengths)
    _add_list_section('Weaknesses', analysis.weaknesses)

    doc.build(elements)
    buffer.seek(0)
    return buffer
