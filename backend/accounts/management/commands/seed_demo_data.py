from collections import Counter
from datetime import timedelta
import os

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.core.validators import validate_email
from django.db import connection, transaction
from django.utils import timezone
from django.utils.text import slugify
from django.contrib.auth.password_validation import validate_password

from accounts.models import User
from applications.models import Application, ApplicationStatusHistory
from notifications.models import Notification
from opportunities.models import (
    Opportunity,
    SavedOpportunity,
    UniversityOpportunityRecommendation,
    UniversityOpportunityRepost,
    UniversityOpportunityValidation,
)
from organizations.models import (
    CompanyProfile,
    UniversityAnnouncement,
    UniversityCompanyPartnership,
    UniversityProfile,
    UniversityRepresentative,
)
from placements.models import ConsentHistory, Placement, PlacementConsent
from profiles.models import StudentExperience, StudentProfile, StudentProject
from taxonomy.models import Country, DegreeLevel, Industry, Language, Skill, Specialty


COMPANIES = [
    ("Atlas Codeworks", "DZ", "Algiers", "Software development", "Builds fictional workflow and civic technology products."),
    ("SignalMesh Telecom", "MA", "Casablanca", "Telecommunications", "A fictional network engineering and telecom software studio."),
    ("Bastion Cyber Labs", "TN", "Tunis", "Cybersecurity", "A fictional security research and managed detection company."),
    ("Meridian AI Studio", "FR", "Lyon", "Artificial Intelligence", "A fictional applied AI lab focused on responsible automation."),
    ("Northstar Fintech", "EG", "Cairo", "Finance", "A fictional digital payments and financial analytics venture."),
    ("Sahara Renewables", "DZ", "Oran", "Energy", "A fictional clean energy engineering and forecasting company."),
    ("Orbit Engineering", "ES", "Valencia", "Engineering", "A fictional engineering design and simulation consultancy."),
    ("Cedar Advisory", "JO", "Amman", "Consulting", "A fictional technology and operations consulting practice."),
    ("CloudHarbor Systems", "CA", "Montreal", "Software development", "A fictional cloud platform and developer tools company."),
    ("Vector Robotics", "DE", "Munich", "Engineering", "A fictional robotics and embedded systems engineering studio."),
    ("BluePeak Analytics", "NL", "Rotterdam", "Data Science", "A fictional data engineering and decision science company."),
    ("Gridline Networks", "SN", "Dakar", "Telecommunications", "A fictional connectivity and network planning company."),
]

UNIVERSITIES = [
    ("Algiers Institute of Digital Systems", "DZ", "Algiers", "Fictional demo institution focused on computing and engineering."),
    ("Casablanca School of Applied Technology", "MA", "Casablanca", "Fictional demo institution with technology and business programs."),
    ("Tunis Center for Engineering Studies", "TN", "Tunis", "Fictional demo institution for software and industrial engineering."),
    ("Nile Valley University of Science", "EG", "Alexandria", "Fictional demo institution for data, science, and communications."),
    ("Lumière Institute of Computing", "FR", "Lyon", "Fictional demo institution for computer science and applied AI."),
    ("Rhine School of Engineering", "DE", "Hamburg", "Fictional demo institution for robotics and electrical engineering."),
    ("Maple Coast University of Technology", "CA", "Montreal", "Fictional demo institution for software and analytics."),
    ("Lowlands Institute of Data and Design", "NL", "Utrecht", "Fictional demo institution for data science and product design."),
]

SPECIALTIES = [
    "Software Engineering", "Computer Science", "Cybersecurity", "Artificial Intelligence",
    "Data Science", "Telecommunications", "Electrical Engineering", "Mechanical Engineering",
    "Finance", "Business Administration", "Energy Systems", "Industrial Engineering",
]

SKILLS = [
    "Python", "Django", "JavaScript", "React", "TypeScript", "PostgreSQL", "Docker", "Linux",
    "Git", "REST APIs", "Cybersecurity", "Network Security", "Machine Learning", "Data Analysis",
    "SQL", "Pandas", "Computer Vision", "Embedded C", "Networking", "Project Management",
    "Cloud Computing", "Power Systems", "CAD", "Financial Modelling",
]

DEGREES = [
    ("Bachelor's degree", 1), ("Engineering degree", 2), ("Master's degree", 3), ("Doctorate", 4),
]

INDUSTRIES = [
    "Software development", "Telecommunications", "Cybersecurity", "Artificial Intelligence",
    "Finance", "Energy", "Engineering", "Consulting", "Data Science",
]

LANGUAGES = [("Arabic", "ar"), ("English", "en"), ("French", "fr"), ("German", "de"), ("Spanish", "es")]

OPPORTUNITY_SPECS = [
    ("Backend Engineering Intern", "INTERNSHIP", "Software Engineering", ("Python", "Django", "PostgreSQL")),
    ("React Frontend Intern", "SUMMER_INTERNSHIP", "Software Engineering", ("React", "JavaScript", "Git")),
    ("Python API Development Intern", "INTERNSHIP", "Computer Science", ("Python", "REST APIs", "PostgreSQL")),
    ("DevOps Automation Intern", "SUMMER_INTERNSHIP", "Computer Science", ("Docker", "Linux", "Git")),
    ("Application Security Intern", "INTERNSHIP", "Cybersecurity", ("Cybersecurity", "Linux", "Python")),
    ("SOC Analyst Intern", "SUMMER_INTERNSHIP", "Cybersecurity", ("Network Security", "Linux", "Networking")),
    ("Cloud Security Engineering PFE", "PFE", "Cybersecurity", ("Cloud Computing", "Cybersecurity", "Docker")),
    ("AI Engineering Intern", "INTERNSHIP", "Artificial Intelligence", ("Machine Learning", "Python", "Data Analysis")),
    ("Machine Learning PFE", "PFE", "Artificial Intelligence", ("Machine Learning", "Pandas", "Python")),
    ("Data Science Intern", "SUMMER_INTERNSHIP", "Data Science", ("Data Analysis", "SQL", "Pandas")),
    ("Natural Language Processing Intern", "INTERNSHIP", "Artificial Intelligence", ("Python", "Machine Learning", "Data Analysis")),
    ("Business Intelligence Intern", "SUMMER_INTERNSHIP", "Data Science", ("SQL", "Data Analysis", "Project Management")),
    ("5G Network Planning Intern", "INTERNSHIP", "Telecommunications", ("Networking", "Linux", "Data Analysis")),
    ("Network Operations Intern", "SUMMER_INTERNSHIP", "Telecommunications", ("Networking", "Linux", "Python")),
    ("Telecom Software PFE", "PFE", "Telecommunications", ("JavaScript", "REST APIs", "PostgreSQL")),
    ("Embedded Systems Intern", "INTERNSHIP", "Electrical Engineering", ("Embedded C", "Linux", "Git")),
    ("Renewable Energy Engineering Intern", "SUMMER_INTERNSHIP", "Energy Systems", ("Power Systems", "Data Analysis", "Project Management")),
    ("Power Systems PFE", "PFE", "Energy Systems", ("Power Systems", "Python", "Data Analysis")),
    ("Mechanical Design Intern", "INTERNSHIP", "Mechanical Engineering", ("CAD", "Project Management", "Data Analysis")),
    ("Industrial Process Engineering Intern", "SUMMER_INTERNSHIP", "Industrial Engineering", ("Project Management", "Data Analysis", "SQL")),
    ("Financial Risk Analytics Intern", "INTERNSHIP", "Finance", ("Financial Modelling", "SQL", "Python")),
    ("Fintech Product Engineering Intern", "SUMMER_INTERNSHIP", "Software Engineering", ("JavaScript", "REST APIs", "PostgreSQL")),
    ("Banking Data Science PFE", "PFE", "Finance", ("Python", "Machine Learning", "Data Analysis")),
    ("Technology Consulting Intern", "INTERNSHIP", "Business Administration", ("Project Management", "Data Analysis", "SQL")),
    ("Digital Transformation Analyst Intern", "SUMMER_INTERNSHIP", "Business Administration", ("Project Management", "SQL", "Data Analysis")),
    ("Cloud Infrastructure Intern", "INTERNSHIP", "Computer Science", ("Cloud Computing", "Docker", "Linux")),
    ("Full Stack Product Intern", "SUMMER_INTERNSHIP", "Software Engineering", ("React", "Python", "REST APIs")),
    ("QA Automation PFE", "PFE", "Computer Science", ("Python", "Git", "REST APIs")),
    ("Robotics Software Intern", "INTERNSHIP", "Mechanical Engineering", ("Embedded C", "Python", "Computer Vision")),
    ("Computer Vision PFE", "PFE", "Artificial Intelligence", ("Computer Vision", "Python", "Machine Learning")),
    ("Geospatial Data Engineering Intern", "SUMMER_INTERNSHIP", "Data Science", ("Python", "PostgreSQL", "Data Analysis")),
    ("Mobile Product Development Intern", "INTERNSHIP", "Software Engineering", ("React", "TypeScript", "Git")),
    ("Database Reliability Intern", "SUMMER_INTERNSHIP", "Computer Science", ("PostgreSQL", "Linux", "Docker")),
    ("Cyber Threat Intelligence Intern", "INTERNSHIP", "Cybersecurity", ("Cybersecurity", "Python", "Network Security")),
    ("Electrical Design Intern", "SUMMER_INTERNSHIP", "Electrical Engineering", ("Power Systems", "CAD", "Project Management")),
    ("International Technology Placement", "PFE", "Computer Science", ("Python", "Networking", "Project Management")),
]

STUDENTS = [
    ("Amira", "Demo 01"), ("Yacine", "Demo 02"), ("Lina", "Demo 03"), ("Sami", "Demo 04"),
    ("Nour", "Demo 05"), ("Karim", "Demo 06"), ("Maya", "Demo 07"), ("Rayan", "Demo 08"),
    ("Salma", "Demo 09"), ("Omar", "Demo 10"), ("Ines", "Demo 11"), ("Adam", "Demo 12"),
    ("Leila", "Demo 13"), ("Elias", "Demo 14"), ("Nadia", "Demo 15"), ("Tarek", "Demo 16"),
    ("Aya", "Demo 17"), ("Sofiane", "Demo 18"),
]


def ensure_reference(model, name, slug, **defaults):
    existing = model.objects.filter(name__iexact=name).first()
    if existing:
        return existing, False
    if model.objects.filter(slug=slug).exists():
        raise CommandError(f"Cannot seed {model.__name__} {name!r}: its slug is already used.")
    return model.objects.get_or_create(name=name, defaults={"slug": slug, **defaults})


class Command(BaseCommand):
    help = "Create fictional, clearly marked StageTrack demo data without changing existing records."

    def add_arguments(self, parser):
        parser.add_argument(
            "--confirm-production",
            action="store_true",
            help="Explicitly allow seeding when production settings or a remote PostgreSQL host are detected.",
        )

    def handle(self, *args, **options):
        remote_database = (
            connection.vendor == "postgresql"
            and connection.settings_dict.get("HOST", "").lower() not in {"", "localhost", "127.0.0.1", "::1"}
        )
        production = bool(getattr(settings, "IS_PRODUCTION", False) or remote_database)
        if production and not options["confirm_production"]:
            raise CommandError("Refusing to seed a production/remote database without --confirm-production.")

        demo_password = os.environ.get("STAGETRACK_DEMO_PASSWORD", "")
        if not demo_password:
            raise CommandError("Set STAGETRACK_DEMO_PASSWORD to an explicit demo-only password before seeding.")
        try:
            validate_password(demo_password)
        except ValidationError as exc:
            raise CommandError("STAGETRACK_DEMO_PASSWORD does not meet the configured password policy.") from exc

        if Country.objects.count() < 195:
            raise CommandError("Country data is incomplete. Apply the taxonomy country migrations before seeding demo data.")

        self.created = Counter()
        with transaction.atomic():
            references = self.seed_taxonomy()
            companies = self.seed_companies(references, demo_password)
            universities = self.seed_universities(references, demo_password)
            opportunities = self.seed_opportunities(references, companies, universities)
            students = self.seed_students(references, universities, demo_password)
            self.seed_activity(students, companies, universities, opportunities)

        self.stdout.write(self.style.SUCCESS("Demo data is ready. Counts below are records created by this run:"))
        positive_counts = {name: count for name, count in self.created.items() if count}
        for name in sorted(positive_counts):
            self.stdout.write(f"  {name}: {positive_counts[name]}")
        if not positive_counts:
            self.stdout.write("  no new records (the seed is already present)")
        self.stdout.write("Demo accounts use @demo.invalid addresses; passwords are not printed.")

    def record(self, label, obj, created):
        self.created[label] += int(created)
        return obj

    def seed_taxonomy(self):
        degrees = {}
        for name, rank in DEGREES:
            obj, created = ensure_reference(DegreeLevel, name, slugify(name), rank=rank)
            self.record("DegreeLevel", obj, created)
            degrees[name] = obj

        specialties = {}
        for name in SPECIALTIES:
            obj, created = ensure_reference(Specialty, name, slugify(name))
            self.record("Specialty", obj, created)
            specialties[name] = obj

        skills = {}
        for name in SKILLS:
            obj, created = ensure_reference(Skill, name, slugify(name))
            self.record("Skill", obj, created)
            skills[name] = obj

        industries = {}
        for name in INDUSTRIES:
            obj, created = ensure_reference(Industry, name, slugify(name))
            self.record("Industry", obj, created)
            industries[name] = obj

        languages = {}
        for name, code in LANGUAGES:
            obj, created = ensure_reference(Language, name, slugify(name), code=code)
            self.record("Language", obj, created)
            languages[name] = obj

        return {"degrees": degrees, "specialties": specialties, "skills": skills, "industries": industries, "languages": languages}

    def ensure_user(self, email, role, first_name, last_name, password):
        try:
            validate_email(email)
        except ValidationError as exc:
            raise CommandError(f"Invalid demo account email configured in seed data: {email}") from exc
        user = User.objects.filter(email=email).first()
        if user:
            if user.role != role or not user.first_name.startswith("Demo"):
                raise CommandError(f"Refusing to use existing non-demo account {email}; no user data was changed.")
            return user, False
        user = User.objects.create_user(
            email=email,
            password=password,
            role=role,
            email_verified=True,
            first_name=first_name,
            last_name=last_name,
        )
        return user, True

    def seed_companies(self, refs, password):
        result = []
        for index, (name, country_code, city, industry_name, description) in enumerate(COMPANIES, start=1):
            email = f"company{index:02d}@demo.invalid"
            user, user_created = self.ensure_user(email, User.Role.COMPANY, "Demo", f"Company {index:02d}", password)
            self.record("User (company)", user, user_created)
            country = Country.objects.get(code=country_code)
            company, created = CompanyProfile.objects.get_or_create(
                user=user,
                defaults={
                    "name": f"Demo {name}",
                    "description": f"[DEMO DATA — FICTIONAL COMPANY] {description}",
                    "website": f"https://company{index:02d}.example.com",
                    "country": country,
                    "city": city,
                    "verified": True,
                    "contact_email": email,
                    "industry": refs["industries"][industry_name],
                    "size": CompanyProfile.Size.SMALL if index % 3 else CompanyProfile.Size.MEDIUM,
                },
            )
            if not created and not company.name.startswith("Demo "):
                raise CommandError(f"Refusing to attach demo opportunities to non-demo company {company.pk}.")
            self.record("CompanyProfile", company, created)
            result.append(company)
        return result

    def seed_universities(self, refs, password):
        result = []
        for index, (name, country_code, city, description) in enumerate(UNIVERSITIES, start=1):
            email = f"university{index:02d}@demo.invalid"
            user, user_created = self.ensure_user(
                email,
                User.Role.UNIVERSITY_REPRESENTATIVE,
                "Demo",
                f"University Representative {index:02d}",
                password,
            )
            self.record("User (university representative)", user, user_created)
            country = Country.objects.get(code=country_code)
            university, created = UniversityProfile.objects.get_or_create(
                user=user,
                defaults={
                    "name": f"Demo {name}",
                    "description": f"[DEMO DATA — FICTIONAL UNIVERSITY] {description}",
                    "website": f"https://university{index:02d}.example.com",
                    "country": country,
                    "city": city,
                    "verified": True,
                    "contact_email": email,
                },
            )
            if not created and not university.name.startswith("Demo "):
                raise CommandError(f"Refusing to modify non-demo university {university.pk}.")
            self.record("UniversityProfile", university, created)
            if created:
                university.degrees.set(list(refs["degrees"].values()))
                university.specialties.set(list(refs["specialties"].values()))
            representative, rep_created = UniversityRepresentative.objects.get_or_create(
                user=user,
                defaults={
                    "university": university,
                    "status": UniversityRepresentative.Status.VERIFIED,
                    "verified_at": timezone.now(),
                    "review_note": "[DEMO] Fictional representative account.",
                },
            )
            if representative.university_id != university.pk:
                raise CommandError(f"Demo representative {email} is already attached to a different university.")
            self.record("UniversityRepresentative", representative, rep_created)
            result.append((university, user))
        return result

    def seed_opportunities(self, refs, companies, universities):
        published = []
        today = timezone.localdate()
        for index, (title, kind, specialty_name, skill_names) in enumerate(OPPORTUNITY_SPECS, start=1):
            company = companies[(index - 1) % len(companies)]
            country = company.country
            start_date = today + timedelta(days=60 + (index % 40))
            deadline = timezone.now() + timedelta(days=18 + (index % 55))
            status_value = Opportunity.Status.DRAFT if index % 9 == 0 else Opportunity.Status.PUBLISHED
            arrangement = (
                Opportunity.WorkArrangement.ON_SITE,
                Opportunity.WorkArrangement.HYBRID,
                Opportunity.WorkArrangement.REMOTE,
            )[(index - 1) % 3]
            opportunity, created = Opportunity.objects.get_or_create(
                company=company,
                title=f"[DEMO-{index:02d}] {title}",
                defaults={
                    "description": (
                        f"[DEMO DATA] Fictional {title.lower()} placement with {company.name}. "
                        "Students will work with a mentor on a scoped project, contribute to team reviews, "
                        "and present their results at the end of the placement."
                    ),
                    "responsibilities": "Contribute to a supervised project, document decisions, and share progress with the team.",
                    "required_qualifications": "Currently enrolled in a relevant degree program; clear written communication; curiosity and reliability.",
                    "opportunity_type": kind,
                    "status": status_value,
                    "applicant_scope": Opportunity.ApplicantScope.BOTH if index % 4 else Opportunity.ApplicantScope.INTERNATIONAL,
                    "work_arrangement": arrangement,
                    "city": company.city,
                    "country": country,
                    "positions": 1 + index % 4,
                    "duration_weeks": (8, 10, 12, 16)[index % 4],
                    "start_date": start_date,
                    "published_at": timezone.now() if status_value == Opportunity.Status.PUBLISHED else None,
                    "application_deadline": deadline,
                    "required_documents": [],
                },
            )
            self.record("Opportunity", opportunity, created)
            if created:
                skill_set = [refs["skills"][name] for name in skill_names]
                opportunity.required_skills.set(skill_set)
                opportunity.degree_requirements.set(
                    [refs["degrees"]["Bachelor's degree"], refs["degrees"]["Master's degree"]]
                )
                opportunity.specialty_requirements.set([refs["specialties"][specialty_name]])
                opportunity.eligible_countries.set([country])
                opportunity.eligible_universities.set([universities[(index - 1) % len(universities)][0]])
                opportunity.required_languages.set([refs["languages"]["English"]])
            if opportunity.status == Opportunity.Status.PUBLISHED and opportunity.application_deadline >= timezone.now():
                published.append(opportunity)
        return published

    def seed_students(self, refs, universities, password):
        today = timezone.localdate()
        result = []
        specialty_names = list(refs["specialties"])
        degree_names = list(refs["degrees"])
        skill_names = list(refs["skills"])
        language_names = list(refs["languages"])
        for index, (first_name, last_name) in enumerate(STUDENTS, start=1):
            email = f"student{index:02d}@demo.invalid"
            user, user_created = self.ensure_user(email, User.Role.STUDENT, f"Demo {first_name}", last_name, password)
            self.record("User (student)", user, user_created)
            university, _ = universities[(index - 1) % len(universities)]
            country = university.country
            specialty = refs["specialties"][specialty_names[(index - 1) % len(specialty_names)]]
            degree = refs["degrees"][degree_names[index % len(degree_names)]]
            profile, created = StudentProfile.objects.get_or_create(
                user=user,
                defaults={
                    "country": country,
                    "city": university.city,
                    "university": university,
                    "degree_level": degree,
                    "specialty": specialty,
                    "academic_year": f"Year {2 + index % 3}",
                    "graduation_year": today.year + 1 + index % 3,
                    "visibility": StudentProfile.Visibility.PUBLIC,
                },
            )
            self.record("StudentProfile", profile, created)
            if created:
                profile.skills.set([refs["skills"][skill_names[(index + offset) % len(skill_names)]] for offset in range(4)])
                profile.languages.set([refs["languages"][language_names[index % len(language_names)]], refs["languages"]["English"]])

            project_title = f"[DEMO] Student portfolio project {index:02d}"
            project, project_created = StudentProject.objects.get_or_create(
                student=profile,
                title=project_title,
                defaults={
                    "description": "Fictional supervised portfolio project demonstrating planning, implementation, and reflection.",
                    "url": "https://projects.example.com/demo",
                    "started_on": today - timedelta(days=240 + index),
                    "completed_on": today - timedelta(days=120 + index),
                },
            )
            self.record("StudentProject", project, project_created)
            experience, exp_created = StudentExperience.objects.get_or_create(
                student=profile,
                title=f"[DEMO] Engineering club contributor {index:02d}",
                organization_name="Demo Campus Technology Club",
                defaults={
                    "description": "Fictional student activity supporting peer workshops and small team projects.",
                    "started_on": today - timedelta(days=365),
                    "is_current": True,
                },
            )
            self.record("StudentExperience", experience, exp_created)
            result.append(profile)
        return result

    def seed_activity(self, students, companies, universities, opportunities):
        if not opportunities:
            raise CommandError("No published opportunities are available to build demo activity.")
        demo_adminless_statuses = [
            Application.Status.SUBMITTED,
            Application.Status.UNDER_REVIEW,
            Application.Status.SHORTLISTED,
            Application.Status.INTERVIEW,
            Application.Status.ACCEPTED,
            Application.Status.REJECTED,
        ]
        applications = []
        for index, student in enumerate(students):
            for offset in range(2):
                opportunity = opportunities[(index * 2 + offset) % len(opportunities)]
                application_status = demo_adminless_statuses[(index * 2 + offset) % len(demo_adminless_statuses)]
                application, created = Application.objects.get_or_create(
                    student=student,
                    opportunity=opportunity,
                    defaults={
                        "status": application_status,
                        "cover_letter": "[DEMO] Fictional application submitted as sample dashboard activity.",
                    },
                )
                self.record("Application", application, created)
                history, history_created = ApplicationStatusHistory.objects.get_or_create(
                    application=application,
                    new_status=application.status,
                    defaults={
                        "previous_status": "",
                        "changed_by": student.user,
                        "note": "[DEMO] Initial sample application status.",
                    },
                )
                self.record("ApplicationStatusHistory", history, history_created)
                notification, notification_created = Notification.objects.get_or_create(
                    user=opportunity.company.user,
                    dedupe_key=f"demo-application:{application.pk}",
                    defaults={
                        "title": "[DEMO] New application received",
                        "message": f"A fictional demo student applied for {opportunity.title}.",
                        "category": "APPLICATION",
                        "target_url": f"/applications/{application.pk}/",
                    },
                )
                self.record("Notification", notification, notification_created)
                applications.append(application)

            for offset in range(2):
                opportunity = opportunities[(index * 3 + offset) % len(opportunities)]
                saved, saved_created = SavedOpportunity.objects.get_or_create(student=student, opportunity=opportunity)
                self.record("SavedOpportunity", saved, saved_created)

        today = timezone.localdate()
        now = timezone.now()
        accepted = [app for app in applications if app.status == Application.Status.ACCEPTED]
        placed_students = set()
        for application in accepted:
            student = application.student
            university = student.university
            if not university or student.pk in placed_students:
                continue
            consent, consent_created = PlacementConsent.objects.get_or_create(
                student=student,
                university=university,
                scope=PlacementConsent.Scope.PLACEMENT,
                defaults={"granted": True, "policy_version": "DEMO-SEED-v1", "granted_at": now},
            )
            self.record("PlacementConsent", consent, consent_created)
            history, history_created = ConsentHistory.objects.get_or_create(
                consent=consent,
                granted=True,
                policy_version="DEMO-SEED-v1",
            )
            self.record("ConsentHistory", history, history_created)
            placement, placement_created = Placement.objects.get_or_create(
                student=student,
                university=university,
                opportunity=application.opportunity,
                defaults={
                    "company": application.opportunity.company,
                    "title": f"[DEMO] {application.opportunity.title}",
                    "starts_on": today - timedelta(days=5),
                    "ends_on": today + timedelta(days=55),
                    "status": Placement.Status.IN_PROGRESS,
                },
            )
            self.record("Placement", placement, placement_created)
            placed_students.add(student.pk)

        for index, (university, representative) in enumerate(universities):
            for offset in range(2):
                opportunity = opportunities[(index * 3 + offset) % len(opportunities)]
                announcement_title = f"[DEMO] Internship briefing {index + 1:02d}-{offset + 1}"
                announcement, announcement_created = UniversityAnnouncement.objects.get_or_create(
                    university=university,
                    title=announcement_title,
                    defaults={
                        "author": representative,
                        "content": "Fictional demo announcement: review current internships, application timelines, and career preparation resources.",
                        "status": UniversityAnnouncement.Status.PUBLISHED,
                        "published_at": now - timedelta(days=offset + 1),
                    },
                )
                self.record("UniversityAnnouncement", announcement, announcement_created)
                recommendation, recommendation_created = UniversityOpportunityRecommendation.objects.get_or_create(
                    university=university,
                    opportunity=opportunity,
                    defaults={"recommended_by": representative, "note": "[DEMO] Sample opportunity selected for this cohort."},
                )
                self.record("UniversityOpportunityRecommendation", recommendation, recommendation_created)
                repost, repost_created = UniversityOpportunityRepost.objects.get_or_create(
                    university=university,
                    opportunity=opportunity,
                    defaults={"reposted_by": representative},
                )
                self.record("UniversityOpportunityRepost", repost, repost_created)
                validation, validation_created = UniversityOpportunityValidation.objects.get_or_create(
                    university=university,
                    opportunity=opportunity,
                    defaults={
                        "requested_by": opportunity.company.user,
                        "reviewed_by": representative,
                        "status": UniversityOpportunityValidation.Status.APPROVED,
                        "comment": "[DEMO] Approved sample validation for the fictional opportunity.",
                        "reviewed_at": now,
                    },
                )
                self.record("UniversityOpportunityValidation", validation, validation_created)

            for company in companies[index::3][:2]:
                partnership, partnership_created = UniversityCompanyPartnership.objects.get_or_create(
                    university=university,
                    company=company,
                    defaults={
                        "agreement_reference": f"DEMO-AGREEMENT-{index + 1:02d}-{company.pk}",
                        "starts_on": today - timedelta(days=30),
                        "ends_on": today + timedelta(days=335),
                        "active": True,
                    },
                )
                self.record("UniversityCompanyPartnership", partnership, partnership_created)

            affiliated_students = [student for student in students if student.university_id == university.pk]
            for student in affiliated_students:
                notification, created = Notification.objects.get_or_create(
                    user=student.user,
                    dedupe_key=f"demo-university:{university.pk}:user:{student.user_id}",
                    defaults={
                        "title": "[DEMO] University opportunity update",
                        "message": f"A fictional demo update is available from {university.name}.",
                        "category": "UNIVERSITY_ANNOUNCEMENT",
                        "target_url": "/student",
                    },
                )
                self.record("Notification", notification, created)
