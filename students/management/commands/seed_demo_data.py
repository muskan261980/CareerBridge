import csv
import secrets
from datetime import timedelta
from decimal import Decimal
from pathlib import Path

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

BASE_DIR = Path(__file__).resolve().parents[3]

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
        "website": "",
        "description": "Demo company showcasing software engineering and technology services.",
        "hr_email": "careers@technova.example.com",
    },
    {
        "name": "CloudSphere Technologies",
        "location": "Hyderabad",
        "website": "",
        "description": "Demo company showcasing cloud computing and enterprise software.",
        "hr_email": "careers@cloudsphere.example.com",
    },
    {
        "name": "DataBridge Analytics",
        "location": "Pune",
        "website": "",
        "description": "Demo company showcasing data analytics and artificial intelligence.",
        "hr_email": "careers@databridge.example.com",
    },
    {
        "name": "NextGen Systems",
        "location": "Gurugram",
        "website": "",
        "description": "Demo company showcasing product development and IT consulting.",
        "hr_email": "careers@nextgen.example.com",
    },
    {
        "name": "PixelCraft Digital",
        "location": "Bhopal",
        "website": "",
        "description": "Demo company showcasing digital products and web development.",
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

STUDENT_SKILLS = [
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


class Command(BaseCommand):
    help = "Create portfolio demo students, companies, jobs and applications."

    def add_arguments(self, parser):
        parser.add_argument(
            "--credentials-file",
            default="demo_student_credentials.csv",
            help="Local CSV file for newly created demo student credentials.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        today = timezone.localdate()

        credentials_path = Path(options["credentials_file"])
        if not credentials_path.is_absolute():
            credentials_path = BASE_DIR / credentials_path

        created = {
            "students": 0,
            "companies": 0,
            "jobs": 0,
            "applications": 0,
        }

        new_credentials = []

        # 1. Skills
        skill_objects = {}

        for name, category in SKILLS:
            skill, _ = Skill.objects.get_or_create(
                name=name,
                defaults={"category": category},
            )
            skill_objects[name] = skill

        # 2. Companies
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

        # 3. Placement administrator
        admin = (
            User.objects.filter(
                role="ADMIN",
                is_active=True,
            )
            .order_by("date_joined")
            .first()
        )

        if not admin:
            raise ValueError(
                "No active placement administrator found. "
                "Create an ADMIN account before running this command."
            )

        # 4. Students and profiles
        student_profiles = []

        for index, data in enumerate(STUDENTS, start=1):
            first_name, last_name, branch, cgpa, tenth, twelfth = data
            email = f"demo.student{index}@example.com"

            user = User.objects.filter(email=email).first()

            if user and user.role != "STUDENT":
                raise ValueError(f"{email} exists but is not a STUDENT account.")

            if user is None:
                password = secrets.token_urlsafe(18)

                user = User.objects.create_user(
                    email=email,
                    password=password,
                    first_name=first_name,
                    last_name=last_name,
                    role="STUDENT",
                    is_active=True,
                )

                new_credentials.append(
                    {
                        "name": f"{first_name} {last_name}",
                        "email": email,
                        "password": password,
                    }
                )

                created["students"] += 1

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

        # 5. Student skills
        for profile, names in zip(student_profiles, STUDENT_SKILLS):
            for skill_name in names:
                StudentSkill.objects.get_or_create(
                    student=profile,
                    skill=skill_objects[skill_name],
                    defaults={"proficiency": "INTERMEDIATE"},
                )

        # 6. Jobs and eligibility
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

            EligibilityCriteria.objects.get_or_create(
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

            for skill_index, skill_name in enumerate(data["skills"]):
                JobRequiredSkill.objects.get_or_create(
                    job=job,
                    skill=skill_objects[skill_name],
                    defaults={"is_mandatory": skill_index == 0},
                )

            job_objects.append(job)

        # 7. Applications, history and notifications
        statuses = [
            Application.Status.APPLIED,
            Application.Status.UNDER_REVIEW,
            Application.Status.SHORTLISTED,
            Application.Status.SELECTED,
            Application.Status.REJECTED,
        ]

        for student_index, profile in enumerate(student_profiles):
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

        # 8. Save newly generated credentials locally.
        if new_credentials:
            credentials_path.parent.mkdir(
                parents=True,
                exist_ok=True,
            )

            file_exists = (
                credentials_path.exists() and credentials_path.stat().st_size > 0
            )

            with credentials_path.open(
                "a",
                newline="",
                encoding="utf-8",
            ) as csv_file:
                writer = csv.DictWriter(
                    csv_file,
                    fieldnames=["name", "email", "password"],
                )

                if not file_exists:
                    writer.writeheader()

                writer.writerows(new_credentials)

        self.stdout.write("")
        self.stdout.write(self.style.SUCCESS("Demo data generation completed."))

        for label, count in created.items():
            self.stdout.write(f"{label.title()} created: {count}")

        self.stdout.write(f"Demo students configured: {len(STUDENTS)}")
        self.stdout.write(f"Demo companies configured: {len(COMPANIES)}")
        self.stdout.write(f"Demo jobs configured: {len(JOBS)}")
        self.stdout.write(f"Total demo applications configured: {len(STUDENTS) * 3}")

        if new_credentials:
            self.stdout.write(
                self.style.SUCCESS(
                    f"New student credentials saved to: {credentials_path}"
                )
            )
        else:
            self.stdout.write(
                self.style.WARNING(
                    "No new accounts were created. Existing passwords "
                    "were preserved, so no credentials were exported."
                )
            )
