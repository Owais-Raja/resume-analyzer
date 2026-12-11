from django.core.management.base import BaseCommand

from jobs.models import Job


SAMPLE_JOBS = [
    {
        'title': 'Python Developer (Sample Opportunity)',
        'company': 'Northstar Cloud Labs (Sample)',
        'category': 'Software Engineering',
        'location': 'Austin, TX (Remote)',
        'work_mode': 'Remote',
        'employment_type': 'Full-time',
        'experience': '1-3 years',
        'experience_years_min': 1,
        'salary_range': '$85,000 - $110,000',
        'salary_min': 85000,
        'education_requirement': 'B.S. in Computer Science or related field',
        'required_skills': ['Python', 'Django', 'PostgreSQL', 'REST API', 'Git', 'Docker', 'Pytest'],
        'description': (
            'Sample opportunity: Build and maintain backend services using Python and Django. '
            'Design relational database schemas in PostgreSQL, write automated unit tests with Pytest, '
            'and collaborate on REST API endpoints in an agile engineering team.'
        ),
        'application_url': 'https://example.com/sample-jobs/python-developer',
    },
    {
        'title': 'Backend Developer (Sample Opportunity)',
        'company': 'FinPulse Systems (Sample)',
        'category': 'Web Development',
        'location': 'New York, NY',
        'work_mode': 'Hybrid',
        'employment_type': 'Full-time',
        'experience': '2-4 years',
        'experience_years_min': 2,
        'salary_range': '$95,000 - $125,000',
        'salary_min': 95000,
        'education_requirement': 'Bachelor degree in Software Engineering or equivalent',
        'required_skills': ['Python', 'Django', 'FastAPI', 'SQL', 'Redis', 'Docker', 'Linux', 'REST API'],
        'description': (
            'Sample opportunity: Architect reliable APIs, optimize SQL queries, implement caching with Redis, '
            'and ensure secure authentication and role-based access control for financial web platforms.'
        ),
        'application_url': 'https://example.com/sample-jobs/backend-developer',
    },
    {
        'title': 'Frontend Developer (Sample Opportunity)',
        'company': 'PixelForge Interactive (Sample)',
        'category': 'Web Development',
        'location': 'San Francisco, CA',
        'work_mode': 'Hybrid',
        'employment_type': 'Full-time',
        'experience': '1-3 years',
        'experience_years_min': 1,
        'salary_range': '$80,000 - $108,000',
        'salary_min': 80000,
        'education_requirement': 'B.S. in Computer Science or Web Design',
        'required_skills': ['HTML', 'CSS', 'JavaScript', 'TypeScript', 'React', 'Bootstrap', 'Git', 'REST API'],
        'description': (
            'Sample opportunity: Create responsive, accessible web interfaces with modern JavaScript, React, '
            'HTML5, and CSS3/Bootstrap. Partner with UI/UX designers to turn prototypes into fast production pages.'
        ),
        'application_url': 'https://example.com/sample-jobs/frontend-developer',
    },
    {
        'title': 'Full Stack Developer (Sample Opportunity)',
        'company': 'BrightPath EdTech (Sample)',
        'category': 'Web Development',
        'location': 'Chicago, IL',
        'work_mode': 'Remote',
        'employment_type': 'Full-time',
        'experience': '2-5 years',
        'experience_years_min': 2,
        'salary_range': '$90,000 - $120,000',
        'salary_min': 90000,
        'education_requirement': 'Bachelor degree in Computer Science',
        'required_skills': ['Python', 'Django', 'JavaScript', 'React', 'HTML', 'CSS', 'SQL', 'Git', 'Docker'],
        'description': (
            'Sample opportunity: Develop end-to-end student learning portals using Django REST backends '
            'and modern frontend frameworks, writing clean tests and responsive templates.'
        ),
        'application_url': 'https://example.com/sample-jobs/full-stack-developer',
    },
    {
        'title': 'Software Engineer - Entry Level (Sample Opportunity)',
        'company': 'Apex Core Technologies (Sample)',
        'category': 'Software Engineering',
        'location': 'Seattle, WA',
        'work_mode': 'Onsite',
        'employment_type': 'Full-time',
        'experience': '0-2 years',
        'experience_years_min': 0,
        'salary_range': '$78,000 - $98,000',
        'salary_min': 78000,
        'education_requirement': 'B.S. in Computer Science or Software Engineering',
        'required_skills': ['Python', 'Java', 'SQL', 'Git', 'REST API', 'Unit Testing', 'Linux'],
        'description': (
            'Sample opportunity: Join our core engineering rotation building modular web and data services, '
            'participating in code reviews, debugging, and automated testing.'
        ),
        'application_url': 'https://example.com/sample-jobs/software-engineer',
    },
    {
        'title': 'Data Analyst (Sample Opportunity)',
        'company': 'InsightGrid Analytics (Sample)',
        'category': 'Data & Analytics',
        'location': 'Boston, MA',
        'work_mode': 'Hybrid',
        'employment_type': 'Full-time',
        'experience': '1-3 years',
        'experience_years_min': 1,
        'salary_range': '$72,000 - $94,000',
        'salary_min': 72000,
        'education_requirement': 'B.S. in Data Science, Statistics, or Computer Science',
        'required_skills': ['Python', 'SQL', 'Pandas', 'NumPy', 'Excel', 'Power BI', 'Tableau', 'Data Analysis'],
        'description': (
            'Sample opportunity: Clean, model, and visualize operational datasets using SQL, Python (Pandas), '
            'and BI dashboards to surface KPI trends for product stakeholders.'
        ),
        'application_url': 'https://example.com/sample-jobs/data-analyst',
    },
    {
        'title': 'UI/UX Designer (Sample Opportunity)',
        'company': 'StudioCraft Digital (Sample)',
        'category': 'Design & UX',
        'location': 'Remote',
        'work_mode': 'Remote',
        'employment_type': 'Full-time',
        'experience': '1-3 years',
        'experience_years_min': 1,
        'salary_range': '$70,000 - $92,000',
        'salary_min': 70000,
        'education_requirement': 'Degree in Interaction Design, HCI, or Portfolio Equivalent',
        'required_skills': ['Figma', 'Adobe XD', 'Wireframing', 'Prototyping', 'User Research', 'UI/UX Design', 'HTML', 'CSS'],
        'description': (
            'Sample opportunity: Lead user research, wireframing, interactive prototyping in Figma, '
            'and design-system documentation for SaaS web applications.'
        ),
        'application_url': 'https://example.com/sample-jobs/ui-ux-designer',
    },
    {
        'title': 'DevOps Engineer (Sample Opportunity)',
        'company': 'SkyScale Infrastructure (Sample)',
        'category': 'DevOps & Cloud',
        'location': 'Denver, CO',
        'work_mode': 'Remote',
        'employment_type': 'Full-time',
        'experience': '3-5 years',
        'experience_years_min': 3,
        'salary_range': '$110,000 - $140,000',
        'salary_min': 110000,
        'education_requirement': 'B.S. in Computer Science or Cloud Systems',
        'required_skills': ['Linux', 'Docker', 'Kubernetes', 'AWS', 'CI/CD', 'Terraform', 'Git', 'Python'],
        'description': (
            'Sample opportunity: Automate CI/CD pipelines, manage containerized workloads in Docker and Kubernetes, '
            'and maintain infrastructure-as-code with Terraform on AWS.'
        ),
        'application_url': 'https://example.com/sample-jobs/devops-engineer',
    },
    {
        'title': 'Java Backend Developer (Sample Opportunity)',
        'company': 'EnterpriseBridge Corp (Sample)',
        'category': 'Software Engineering',
        'location': 'Dallas, TX',
        'work_mode': 'Onsite',
        'employment_type': 'Full-time',
        'experience': '2-4 years',
        'experience_years_min': 2,
        'salary_range': '$92,000 - $118,000',
        'salary_min': 92000,
        'education_requirement': 'B.S. in Computer Science',
        'required_skills': ['Java', 'Spring Boot', 'SQL', 'MySQL', 'REST API', 'Git', 'Docker'],
        'description': (
            'Sample opportunity: Design and implement Spring Boot microservices backed by relational SQL databases '
            'with comprehensive integration testing and clean API contracts.'
        ),
        'application_url': 'https://example.com/sample-jobs/java-developer',
    },
    {
        'title': 'Digital Marketing Specialist (Sample Opportunity)',
        'company': 'GrowthWave Media (Sample)',
        'category': 'Digital Marketing',
        'location': 'Los Angeles, CA',
        'work_mode': 'Hybrid',
        'employment_type': 'Full-time',
        'experience': '1-3 years',
        'experience_years_min': 1,
        'salary_range': '$58,000 - $76,000',
        'salary_min': 58000,
        'education_requirement': 'Bachelor degree in Marketing, Communications, or Business',
        'required_skills': ['SEO', 'SEM', 'Google Analytics', 'Content Marketing', 'Social Media Marketing', 'Email Marketing', 'Excel'],
        'description': (
            'Sample opportunity: Plan and optimize multi-channel digital campaigns across SEO, paid search, '
            'email automation, and Google Analytics conversion tracking.'
        ),
        'application_url': 'https://example.com/sample-jobs/digital-marketing',
    },
]


class Command(BaseCommand):
    help = 'Populate the database with clearly labeled sample job listings for local testing and demo.'

    def handle(self, *args, **options):
        created_count = 0
        updated_count = 0
        for item in SAMPLE_JOBS:
            _, created = Job.objects.update_or_create(
                title=item['title'],
                company=item['company'],
                defaults={
                    'category': item['category'],
                    'location': item['location'],
                    'work_mode': item['work_mode'],
                    'employment_type': item['employment_type'],
                    'experience': item['experience'],
                    'experience_years_min': item['experience_years_min'],
                    'salary_range': item['salary_range'],
                    'salary_min': item['salary_min'],
                    'education_requirement': item['education_requirement'],
                    'required_skills': item['required_skills'],
                    'description': item['description'],
                    'application_url': item['application_url'],
                    'is_sample': True,
                    'is_active': True,
                },
            )
            if created:
                created_count += 1
            else:
                updated_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Sample jobs seeded successfully: {created_count} created, {updated_count} updated.'
            )
        )
