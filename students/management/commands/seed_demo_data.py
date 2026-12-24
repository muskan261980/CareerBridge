from datetime import timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils import timezone

from students.models import StudentProfile, Skill, StudentSkill
from companies.models import Company
from jobs.models import (
    Job,
    EligibilityCriteria,
    JobEligibleBranch,
    JobRequiredSkill,
)
from applications.models import (
    Application,
    ApplicationStatusHistory,
    Notification,
)

User = get_user_model()

DEMO_PASSWORD = "DemoStudent@123"

STUDENTS = [
    ("Aarav", "Sharma", "CSE", "8.70", "91", "88"),
    ("Ananya", "Verma", "AIML", "9.10", "94", "92"),
    ("Rohan", "Patel", "IT", "7.80", "82", "79"),
    ("Priya", "Singh", "ECE", "8.20", "88", "85"),
    ("Aditya", "Gupta", "CSE", "7.20", "76", "81"),
    ("Sneha", "Jain", "AIML", "9.30", "96", "94"),
    ("Kabir", "Khan", "ME", "7.60", "80", "77"),
    ("Isha", "Mehta", "IT", "8.50", "90", "87"),
    ("Dev", "Malhotra", "CSE", "6.80", "72", "70"),
    ("Kavya", "Rao", "ECE", "8.90", "93", "91"),
]

COMPANIES = [
    {
        "name": "TechNova Solutions",
        "location": "Bengaluru",
        "website": "https://example.com",
        "description": "Software engineering and technology services company.",
        "hr_email": "careers@technova.example.com",
    },
    {
        "name": "CloudSphere Technologies",
        "location": "Hyderabad",
        "website": "https://example.com",
        "description": "Cloud computing and enterprise software company.",
        "hr_email": "careers@cloudsphere.example.com",
    },
    {
        "name": "DataBridge Analytics",
        "location": "Pune",
        "website": "https://example.com",
        "description": "Data analytics and artificial intelligence company.",
        "hr_email": "careers@databridge.example.com",
    },
    {
        "name": "NextGen Systems",
        "location": "Gurugram",
        "website": "https://example.com",
        "description": "Product development and IT consulting company.",
        "hr_email": "careers@nextgen.example.com",
    },
    {
        "name": "PixelCraft Digital",
        "location": "Bhopal",
        "website": "https://example.com",
        "description": "Digital products and web development company.",
        "hr_email": "careers@pixelcraft.example.com",
    },
]

SKILLS = [
    ("Python", "LANGUAGE"),
    ("Java", "LANGUAGE"),
    ("C++", "LANGUAGE"),
    ("JavaScript", "LANGUAGE"),
    ("Django", "FRAMEWORK"),
    ("React", "FRAMEWORK"),
    ("SQL", "DATABASE"),
    ("PostgreSQL", "DATABASE"),
    ("Git", "TOOL"),
    ("Machine Learning", "OTHER"),
    ("Data Structures", "OTHER"),
]

JOBS = [
    {
        "company": "TechNova Solutions",
        "title": "Python Backend Developer",
        "description": "Develop and maintain scalable backend applications using Python and Django.",
        "location": "Bengaluru",
        "type": Job.EmploymentType.FULL_TIME,
        "package": "8.00",
        "cgpa": "7.00",
        "tenth": "60",
        "twelfth": "60",
        "branches": ["CSE", "AIML", "IT"],
        "skills": ["Python", "Django", "SQL"],
    },
    {
        "company": "TechNova Solutions",
        "title": "Java Software Engineer",
        "description": "Work on enterprise applications and backend services using Java.",
        "location": "Bengaluru",
        "type": Job.EmploymentType.FULL_TIME,
        "package": "7.50",
        "cgpa": "7.00",
        "tenth": "60",
        "twelfth": "60",
        "branches": ["CSE", "IT", "ECE"],
        "skills": ["Java", "Data Structures", "SQL"],
    },
    {
        "company": "CloudSphere Technologies",
        "title": "Cloud Engineering Intern",
        "description": "Assist with cloud application development and deployment.",
        "location": "Hyderabad",
        "type": Job.EmploymentType.INTERNSHIP,
        "package": "4.00",
        "cgpa": "6.50",
        "tenth": "55",
        "twelfth": "55",
        "branches": ["CSE", "AIML", "IT", "ECE"],
        "skills": ["Python", "Git"],
    },
    {
        "company": "CloudSphere Technologies",
        "title": "Full Stack Developer",
        "description": "Build web applications using React and Python-based backend services.",
        "location": "Hyderabad",
        "type": Job.EmploymentType.FULL_TIME,
        "package": "9.00",
        "cgpa": "7.50",
        "tenth": "65",
        "twelfth": "60",
        "branches": ["CSE", "IT", "AIML"],
        "skills": ["Python", "React", "JavaScript"],
    },
    {
        "company": "DataBridge Analytics",
        "title": "Machine Learning Engineer",
        "description": "Build machine learning pipelines and analyze structured datasets.",
        "location": "Pune",
        "type": Job.EmploymentType.FULL_TIME,
        "package": "10.00",
        "cgpa": "8.00",
        "tenth": "70",
        "twelfth": "65",
        "branches": ["CSE", "AIML", "IT"],
        "skills": ["Python", "Machine Learning", "SQL"],
    },
    {
        "company": "DataBridge Analytics",
        "title": "Data Analyst Intern",
        "description": "Analyze datasets and prepare reports for business teams.",
        "location": "Pune",
        "type": Job.EmploymentType.INTERNSHIP,
        "package": "3.50",
        "cgpa": "6.50",
        "tenth": "55",
        "twelfth": "55",
        "branches": ["CSE", "AIML", "IT", "ECE"],
        "skills": ["Python", "SQL"],
    },
    {
        "company": "NextGen Systems",
        "title": "C++ Software Developer",
        "description": "Develop software modules using C++ and problem-solving techniques.",
        "location": "Gurugram",
        "type": Job.EmploymentType.FULL_TIME,
        "package": "8.50",
        "cgpa": "7.00",
        "tenth": "60",
        "twelfth": "60",
        "branches": ["CSE", "IT", "ECE", "ME"],
        "skills": ["C++", "Data Structures", "Git"],
    },
    {
        "company": "PixelCraft Digital",
        "title": "Junior Web Developer",
        "description": "Develop and maintain responsive web applications.",
        "location": "Bhopal",
        "type": Job.EmploymentType.FULL_TIME,
        "package": "5.50",
        "cgpa": "6.50",
        "tenth": "55",
        "twelfth": "55",
        "branches": ["CSE", "IT", "AIML", "ECE"],
        "skills": ["JavaScript", "React", "Git"],
    },
]


class Command(BaseCommand):
    help = (
        "Create sample students, companies, jobs, skills, "
        "applications and notifications."
    )

    @transaction.atomic
    def handle(self, *args, **options):
        today = timezone.localdate()

        created = {
            "students": 0,
            "companies": 0,
            "jobs": 0,
            "applications": 0,
        }

        # 1. Create skills.
        skill_objects = {}

        for name, category in SKILLS:
            skill, _ = Skill.objects.get_or_create(
                name=name,
                defaults={"category": category},
            )
            skill_objects[name] = skill

        # 2. Create companies.
        company_objects = {}

        for data in COMPANIES:
            company, was_created = Company.objects.get_or_create(
                name=data["name"],
                defaults={
                    "location": data["location"],
                    "website": data["website"],
                    "description": data["description"],
                    "hr_email": data["hr_email"],
                    "is_active": True,
                },
            )

            company_objects[data["name"]] = company

            if was_created:
                created["companies"] += 1

        # 3. Find an existing placement administrator.
        admin = User.objects.filter(
            role="ADMIN",
            is_active=True,
        ).first()

        # 4. Create students and their profiles.
        student_profiles = []

        for index, data in enumerate(STUDENTS, start=1):
            first_name, last_name, branch, cgpa, tenth, twelfth = data

            email = f"demo.student{index}@example.com"

            user, user_created = User.objects.get_or_create(
                email=email,
                defaults={
                    "first_name": first_name,
                    "last_name": last_name,
                    "role": "STUDENT",
                    "is_active": True,
                },
            )

            if user_created:
                user.set_password(DEMO_PASSWORD)
                user.save(update_fields=["password"])
                created["students"] += 1

            # The existing student signal normally creates this profile.
            # get_or_create also safely handles an existing profile.
            profile, _ = StudentProfile.objects.get_or_create(
                user=user,
            )

            profile.enrollment_number = (
                profile.enrollment_number or f"DEMO2026{index:03d}"
            )
            profile.branch = branch
            profile.graduation_year = 2027
            profile.cgpa = Decimal(cgpa)
            profile.tenth_percentage = Decimal(tenth)
            profile.twelfth_percentage = Decimal(twelfth)
            profile.phone = profile.phone or f"90000000{index:02d}"
            profile.save()

            student_profiles.append(profile)

        # 5. Assign skills to students.
        student_skill_names = [
            ["Python", "Django", "SQL", "Git", "Data Structures"],
            ["Python", "Machine Learning", "SQL", "Git"],
            ["Java", "SQL", "Git", "Data Structures"],
            ["Python", "JavaScript", "React", "Git"],
            ["C++", "Data Structures", "Git"],
            ["Python", "Machine Learning", "Django", "SQL"],
            ["C++", "Java", "Git"],
            ["Python", "Django", "PostgreSQL", "SQL"],
            ["JavaScript", "React", "Git"],
            ["Python", "Java", "SQL", "Data Structures"],
        ]

        for profile, names in zip(
            student_profiles,
            student_skill_names,
        ):
            for skill_name in names:
                StudentSkill.objects.get_or_create(
                    student=profile,
                    skill=skill_objects[skill_name],
                    defaults={"proficiency": "INTERMEDIATE"},
                )

        # 6. Create jobs and their eligibility criteria.
        job_objects = []

        for data in JOBS:
            company = company_objects[data["company"]]

            job, was_created = Job.objects.get_or_create(
                company=company,
                title=data["title"],
                defaults={
                    "description": data["description"],
                    "location": data["location"],
                    "employment_type": data["type"],
                    "package_lpa": Decimal(data["package"]),
                    "application_deadline": today + timedelta(days=30),
                    "status": Job.Status.OPEN,
                    "posted_by": admin,
                },
            )

            if was_created:
                created["jobs"] += 1

            criteria, _ = EligibilityCriteria.objects.get_or_create(
                job=job,
                defaults={
                    "min_cgpa": Decimal(data["cgpa"]),
                    "min_tenth_percentage": Decimal(data["tenth"]),
                    "min_twelfth_percentage": Decimal(data["twelfth"]),
                },
            )

            for branch in data["branches"]:
                JobEligibleBranch.objects.get_or_create(
                    job=job,
                    branch=branch,
                )

            for index, skill_name in enumerate(data["skills"]):
                JobRequiredSkill.objects.get_or_create(
                    job=job,
                    skill=skill_objects[skill_name],
                    defaults={"is_mandatory": index == 0},
                )

            job_objects.append(job)

        # 7. Create applications, status history and notifications.
        statuses = [
            Application.Status.APPLIED,
            Application.Status.UNDER_REVIEW,
            Application.Status.SHORTLISTED,
            Application.Status.SELECTED,
            Application.Status.REJECTED,
        ]

        for student_index, profile in enumerate(student_profiles):
            # Each student applies to three jobs.
            for offset in range(3):
                job_index = (student_index + offset) % len(job_objects)
                job = job_objects[job_index]

                status = statuses[(student_index + offset) % len(statuses)]

                application, was_created = Application.objects.get_or_create(
                    student=profile,
                    job=job,
                    defaults={"status": status},
                )

                if not was_created:
                    continue

                created["applications"] += 1

                ApplicationStatusHistory.objects.create(
                    application=application,
                    previous_status="",
                    new_status=Application.Status.APPLIED,
                    changed_by=admin,
                    remarks="Demo application submitted.",
                )

                if status != Application.Status.APPLIED:
                    ApplicationStatusHistory.objects.create(
                        application=application,
                        previous_status=Application.Status.APPLIED,
                        new_status=status,
                        changed_by=admin,
                        remarks="Demo status update.",
                    )

                Notification.objects.get_or_create(
                    recipient=profile.user,
                    application=application,
                    title="Demo Application Update",
                    defaults={
                        "message": (
                            f"Your application for {job.title} at "
                            f"{job.company.name} has been created "
                            f"with status: {status.label}."
                        ),
                        "is_read": False,
                    },
                )

        self.stdout.write("")
        self.stdout.write(self.style.SUCCESS("Demo data generation completed."))
        self.stdout.write("----------------------------------------")

        for label, count in created.items():
            self.stdout.write(f"{label.title()} created: {count}")

        self.stdout.write("----------------------------------------")
        self.stdout.write(f"Demo student accounts: {len(STUDENTS)}")
        self.stdout.write(f"Demo companies configured: {len(COMPANIES)}")
        self.stdout.write(f"Demo jobs configured: {len(JOBS)}")
        self.stdout.write(
            "Demo student password for newly created accounts: " f"{DEMO_PASSWORD}"
        )
        self.stdout.write(
            self.style.WARNING(
                "Use these demo credentials only in development. "
                "Change or remove demo accounts before production."
            )
        )
