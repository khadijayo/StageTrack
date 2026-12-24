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
from django.db.models import Q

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
    ("Atlas Codeworks", "DZ", "Algiers", "Software development", "Product engineering studio building workflow tools for public services and growing businesses."),
    ("SignalMesh Telecom", "MA", "Casablanca", "Telecommunications", "Network engineering and software teams supporting the design and operation of modern communications systems."),
    ("Bastion Cyber Labs", "TN", "Tunis", "Cybersecurity", "Security specialists working across application testing, threat monitoring, and incident readiness."),
    ("Meridian AI Studio", "FR", "Lyon", "Artificial Intelligence", "Applied research and engineering group developing practical machine learning systems for business operations."),
    ("Northstar Fintech", "EG", "Cairo", "Finance", "Financial technology team focused on digital payment workflows and data-informed risk operations."),
    ("Sahara Renewables", "DZ", "Oran", "Energy", "Engineering group working on renewable energy planning, grid integration, and performance analysis."),
    ("Orbit Engineering", "ES", "Valencia", "Engineering", "Design consultancy using simulation and systems engineering to solve industrial challenges."),
    ("Cedar Advisory", "JO", "Amman", "Consulting", "Technology and operations consultancy helping teams map processes and deliver service improvements."),
    ("CloudHarbor Systems", "CA", "Montreal", "Software development", "Cloud platform team building developer tools and dependable services for distributed applications."),
    ("Vector Robotics", "DE", "Munich", "Engineering", "Robotics engineering group combining embedded software, sensing, and prototyping for industrial use cases."),
    ("BluePeak Analytics", "NL", "Rotterdam", "Data Science", "Data engineering and analytics practice helping organizations turn operational data into useful decisions."),
    ("Gridline Networks", "SN", "Dakar", "Telecommunications", "Connectivity planning team working on network coverage, infrastructure analysis, and service reliability."),
]

UNIVERSITIES = [
    ("Algiers Institute of Digital Systems", "DZ", "Algiers", "An applied technology institute with programs in computing, information systems, and engineering practice."),
    ("Casablanca School of Applied Technology", "MA", "Casablanca", "A multidisciplinary school combining professional technology education with business and design studies."),
    ("Tunis Center for Engineering Studies", "TN", "Tunis", "An engineering institution offering project-based study in software, industrial systems, and applied sciences."),
    ("Nile Valley University of Science", "EG", "Alexandria", "A science-focused university with teaching and research programs in data, communications, and applied engineering."),
    ("Lumière Institute of Computing", "FR", "Lyon", "A computing institute with coursework and applied research in software systems, data, and intelligent applications."),
    ("Rhine School of Engineering", "DE", "Hamburg", "An engineering school emphasizing laboratory work and industry projects in robotics and electrical systems."),
    ("Maple Coast University of Technology", "CA", "Montreal", "A technology university bringing together computing, analytics, and collaborative product development."),
    ("Lowlands Institute of Data and Design", "NL", "Utrecht", "An interdisciplinary institute connecting data science, product design, and responsible digital services."),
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
    ("Backend Engineering Intern", "INTERNSHIP", "Software Engineering", ("Python", "Django", "PostgreSQL"), "Help deliver API features for a multi-tenant workflow product, from data modelling through production monitoring."),
    ("React Frontend Intern", "SUMMER_INTERNSHIP", "Software Engineering", ("React", "JavaScript", "Git"), "Work on accessible interface components and responsive application flows used by operations teams."),
    ("Python API Development Intern", "INTERNSHIP", "Computer Science", ("Python", "REST APIs", "PostgreSQL"), "Contribute to service endpoints that connect customer-facing tools with internal data systems."),
    ("DevOps Automation Intern", "SUMMER_INTERNSHIP", "Computer Science", ("Docker", "Linux", "Git"), "Improve development environments and deployment workflows for a small cloud engineering team."),
    ("Application Security Intern", "INTERNSHIP", "Cybersecurity", ("Cybersecurity", "Linux", "Python"), "Support secure code reviews and help document practical remediation guidance for product teams."),
    ("Security Operations Analyst Intern", "SUMMER_INTERNSHIP", "Cybersecurity", ("Network Security", "Linux", "Networking"), "Assist analysts with alert triage, event enrichment, and concise incident records."),
    ("Cloud Security Engineering PFE", "PFE", "Cybersecurity", ("Cloud Computing", "Cybersecurity", "Docker"), "Develop a scoped final-year project on cloud configuration review and repeatable security checks."),
    ("Applied AI Engineering Intern", "INTERNSHIP", "Artificial Intelligence", ("Machine Learning", "Python", "Data Analysis"), "Prototype a machine-learning workflow and evaluate how it performs against a clearly defined business task."),
    ("Machine Learning PFE Project", "PFE", "Artificial Intelligence", ("Machine Learning", "Pandas", "Python"), "Build and evaluate a reproducible model pipeline, documenting data choices, limitations, and results."),
    ("Data Science Intern", "SUMMER_INTERNSHIP", "Data Science", ("Data Analysis", "SQL", "Pandas"), "Explore operational datasets, validate useful metrics, and present findings to product stakeholders."),
    ("Language Technology Intern", "INTERNSHIP", "Artificial Intelligence", ("Python", "Machine Learning", "Data Analysis"), "Assess text-processing approaches for multilingual support content and prepare a small evaluation set."),
    ("Business Intelligence Intern", "SUMMER_INTERNSHIP", "Data Science", ("SQL", "Data Analysis", "Project Management"), "Turn reporting questions into documented data definitions and maintainable dashboard views."),
    ("5G Network Planning Intern", "INTERNSHIP", "Telecommunications", ("Networking", "Linux", "Data Analysis"), "Assist with coverage analysis and compare planning assumptions across selected network scenarios."),
    ("Network Operations Intern", "SUMMER_INTERNSHIP", "Telecommunications", ("Networking", "Linux", "Python"), "Work alongside operations engineers to review service indicators and improve routine diagnostic scripts."),
    ("Telecom Service Platform PFE", "PFE", "Telecommunications", ("JavaScript", "REST APIs", "PostgreSQL"), "Design a final-year project around service provisioning workflows and integration between platform components."),
    ("Embedded Systems Intern", "INTERNSHIP", "Electrical Engineering", ("Embedded C", "Linux", "Git"), "Implement and test firmware changes for a connected device prototype with guidance from hardware engineers."),
    ("Renewable Energy Engineering Intern", "SUMMER_INTERNSHIP", "Energy Systems", ("Power Systems", "Data Analysis", "Project Management"), "Support solar project assessments by organizing site assumptions and reviewing generation estimates."),
    ("Power Systems PFE Project", "PFE", "Energy Systems", ("Power Systems", "Python", "Data Analysis"), "Study a grid integration question and compare operating scenarios using documented engineering assumptions."),
    ("Mechanical Design Intern", "INTERNSHIP", "Mechanical Engineering", ("CAD", "Project Management", "Data Analysis"), "Prepare design iterations, maintain drawing notes, and contribute to prototype review meetings."),
    ("Industrial Process Engineering Intern", "SUMMER_INTERNSHIP", "Industrial Engineering", ("Project Management", "Data Analysis", "SQL"), "Map a production process and use basic operational data to identify opportunities for improvement."),
    ("Financial Risk Analytics Intern", "INTERNSHIP", "Finance", ("Financial Modelling", "SQL", "Python"), "Help validate portfolio reporting inputs and document assumptions used in risk analysis."),
    ("Fintech Product Engineering Intern", "SUMMER_INTERNSHIP", "Software Engineering", ("JavaScript", "REST APIs", "PostgreSQL"), "Contribute to payment product improvements across API integrations, user journeys, and test coverage."),
    ("Banking Data Science PFE", "PFE", "Finance", ("Python", "Machine Learning", "Data Analysis"), "Complete a supervised study of a financial data problem, including a baseline, evaluation, and limitations."),
    ("Technology Consulting Intern", "INTERNSHIP", "Business Administration", ("Project Management", "Data Analysis", "SQL"), "Assist with process discovery, stakeholder interviews, and structured analysis for client projects."),
    ("Digital Transformation Analyst Intern", "SUMMER_INTERNSHIP", "Business Administration", ("Project Management", "SQL", "Data Analysis"), "Document service workflows and help teams define practical measures for a digital improvement initiative."),
    ("Cloud Infrastructure Intern", "INTERNSHIP", "Computer Science", ("Cloud Computing", "Docker", "Linux"), "Support infrastructure-as-code reviews and improve observability for shared development services."),
    ("Full Stack Product Intern", "SUMMER_INTERNSHIP", "Software Engineering", ("React", "Python", "REST APIs"), "Pair with product engineers on a small feature spanning the user interface and service layer."),
    ("Quality Automation PFE", "PFE", "Computer Science", ("Python", "Git", "REST APIs"), "Design an automated test strategy for service workflows and report on reliability gaps."),
    ("Robotics Software Intern", "INTERNSHIP", "Mechanical Engineering", ("Embedded C", "Python", "Computer Vision"), "Integrate sensor data with prototype control software and help evaluate behavior in repeatable tests."),
    ("Computer Vision PFE Project", "PFE", "Artificial Intelligence", ("Computer Vision", "Python", "Machine Learning"), "Investigate a visual inspection task and compare model performance under realistic image conditions."),
    ("Geospatial Data Engineering Intern", "SUMMER_INTERNSHIP", "Data Science", ("Python", "PostgreSQL", "Data Analysis"), "Prepare location datasets for analysis, checking coordinate quality and documenting transformations."),
    ("Mobile Product Development Intern", "INTERNSHIP", "Software Engineering", ("React", "TypeScript", "Git"), "Build and test a mobile-friendly product flow with attention to accessibility and device behavior."),
    ("Database Reliability Intern", "SUMMER_INTERNSHIP", "Computer Science", ("PostgreSQL", "Linux", "Docker"), "Assist with query reviews, backup checks, and operational notes for PostgreSQL-backed services."),
    ("Cyber Threat Intelligence Intern", "INTERNSHIP", "Cybersecurity", ("Cybersecurity", "Python", "Network Security"), "Collect and organize threat indicators, then summarize relevance for defensive monitoring."),
    ("Electrical Design Intern", "SUMMER_INTERNSHIP", "Electrical Engineering", ("Power Systems", "CAD", "Project Management"), "Prepare electrical design documentation and coordinate review comments across project disciplines."),
    ("International Technology Placement", "PFE", "Computer Science", ("Python", "Networking", "Project Management"), "Work with a distributed project group to deliver a scoped technical study and communicate the outcome."),
]

STUDENTS = [
    ("Amira", "Bensaid"), ("Yacine", "Haddad"), ("Lina", "Benali"), ("Sami", "Mansouri"),
    ("Nour", "Khelifi"), ("Karim", "Amrani"), ("Maya", "Saidi"), ("Rayan", "Rahmani"),
    ("Salma", "Ferhat"), ("Omar", "Cherif"), ("Ines", "Belkacem"), ("Adam", "Ait Ali"),
    ("Leila", "Benyahia"), ("Elias", "Merabet"), ("Nadia", "Hamdi"), ("Tarek", "Bouzid"),
    ("Aya", "Mecheri"), ("Sofiane", "Daoud"),
]


def ensure_reference(model, name, slug, **defaults):
    existing = model.objects.filter(name__iexact=name).first()
    if existing:
        return existing, False
    if model.objects.filter(slug=slug).exists():
        raise CommandError(f"Cannot seed {model.__name__} {name!r}: its slug is already used.")
    return model.objects.get_or_create(name=name, defaults={"slug": slug, **defaults})


class Command(BaseCommand):
    help = "Create or refresh StageTrack demo records without deleting data or changing real accounts."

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
            if user.role != role or not user.is_demo_account:
                raise CommandError(f"Refusing to use existing non-demo account {email}; no user data was changed.")
            if user.first_name != first_name or user.last_name != last_name:
                user.first_name = first_name
                user.last_name = last_name
                user.save(update_fields=("first_name", "last_name"))
            return user, False
        user = User.objects.create_user(
            email=email,
            password=password,
            role=role,
            email_verified=True,
            is_demo_account=True,
            first_name=first_name,
            last_name=last_name,
        )
        return user, True

    def seed_companies(self, refs, password):
        result = []
        for index, (name, country_code, city, industry_name, description) in enumerate(COMPANIES, start=1):
            email = f"company{index:02d}@demo.invalid"
            user, user_created = self.ensure_user(email, User.Role.COMPANY, name, "", password)
            self.record("User (company)", user, user_created)
            country = Country.objects.get(code=country_code)
            company_values = {
                "name": name,
                "description": description,
                "website": "",
                "country": country,
                "city": city,
                "verified": True,
                "contact_email": email,
                "industry": refs["industries"][industry_name],
                "size": CompanyProfile.Size.SMALL if index % 3 else CompanyProfile.Size.MEDIUM,
            }
            company, created = CompanyProfile.objects.get_or_create(
                user=user,
                defaults=company_values,
            )
            if not created:
                for field, value in company_values.items():
                    setattr(company, field, value)
                company.save()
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
                ("Nadia", "Sami", "Ines", "Omar", "Leila", "Adam", "Maya", "Yacine")[index - 1],
                ("Bouzid", "Ferhat", "Merabet", "Haddad", "Bensaid", "Amrani", "Rahmani", "Cherif")[index - 1],
                password,
            )
            self.record("User (university representative)", user, user_created)
            country = Country.objects.get(code=country_code)
            university_values = {
                "name": name,
                "description": description,
                "website": "",
                "country": country,
                "city": city,
                "verified": True,
                "contact_email": email,
            }
            university, created = UniversityProfile.objects.get_or_create(
                user=user,
                defaults=university_values,
            )
            if not created:
                for field, value in university_values.items():
                    setattr(university, field, value)
                university.save()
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
                    "review_note": "Affiliation reviewed by the university administration.",
                },
            )
            if representative.university_id != university.pk:
                raise CommandError(f"Demo representative {email} is already attached to a different university.")
            if representative.review_note.startswith("[DEMO]"):
                representative.review_note = "Affiliation reviewed by the university administration."
                representative.save(update_fields=("review_note",))
            self.record("UniversityRepresentative", representative, rep_created)
            result.append((university, user))
        return result

    def seed_opportunities(self, refs, companies, universities):
        published = []
        today = timezone.localdate()
        for index, (title, kind, specialty_name, skill_names, description) in enumerate(OPPORTUNITY_SPECS, start=1):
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
            legacy_title = f"[DEMO-{index:02d}] {title}"
            opportunity = Opportunity.objects.filter(company=company).filter(
                Q(title=legacy_title) | Q(title=title)
            ).first()
            created = opportunity is None
            if created:
                opportunity = Opportunity.objects.create(
                    company=company,
                    title=title,
                    description=description,
                    responsibilities=(
                        "Work with the project team to plan tasks, review implementation choices, and document the outcome."
                        if index % 2 else
                        "Collaborate with a supervisor, share progress in regular reviews, and present findings at the end of the placement."
                    ),
                    required_qualifications=(
                        "Current study in a related subject is helpful. Applicants should be ready to explain their interests and approach to learning."
                        if index % 3 else
                        "A relevant academic background and clear communication are useful; practical experience is welcome but not required."
                    ),
                    opportunity_type=kind,
                    status=status_value,
                    applicant_scope=Opportunity.ApplicantScope.BOTH,
                    work_arrangement=arrangement,
                    city=company.city,
                    country=country,
                    positions=1 + index % 4,
                    duration_weeks=(8, 10, 12, 16)[index % 4],
                    start_date=start_date,
                    published_at=timezone.now() if status_value == Opportunity.Status.PUBLISHED else None,
                    application_deadline=deadline,
                    required_documents=[],
                )
            else:
                opportunity.title = title
                opportunity.description = description
                opportunity.responsibilities = (
                    "Work with the project team to plan tasks, review implementation choices, and document the outcome."
                    if index % 2 else
                    "Collaborate with a supervisor, share progress in regular reviews, and present findings at the end of the placement."
                )
                opportunity.required_qualifications = (
                    "Current study in a related subject is helpful. Applicants should be ready to explain their interests and approach to learning."
                    if index % 3 else
                    "A relevant academic background and clear communication are useful; practical experience is welcome but not required."
                )
                opportunity.save(update_fields=("title", "description", "responsibilities", "required_qualifications", "updated_at"))
            self.record("Opportunity", opportunity, created)
            opportunity.required_skills.set([refs["skills"][name] for name in skill_names])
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
            user, user_created = self.ensure_user(email, User.Role.STUDENT, first_name, last_name, password)
            self.record("User (student)", user, user_created)
            university, _ = universities[(index - 1) % len(universities)]
            country = university.country
            specialty = refs["specialties"][specialty_names[(index - 1) % len(specialty_names)]]
            degree = refs["degrees"][degree_names[index % len(degree_names)]]
            profile_values = {
                "country": country,
                "city": university.city,
                "university": university,
                "degree_level": degree,
                "specialty": specialty,
                "academic_year": f"Year {2 + index % 3}",
                "graduation_year": today.year + 1 + index % 3,
                "visibility": StudentProfile.Visibility.PUBLIC,
            }
            profile, created = StudentProfile.objects.get_or_create(
                user=user,
                defaults=profile_values,
            )
            if not created:
                for field, value in profile_values.items():
                    setattr(profile, field, value)
                profile.save()
            self.record("StudentProfile", profile, created)
            profile.skills.set([refs["skills"][skill_names[(index + offset) % len(skill_names)]] for offset in range(4)])
            profile.languages.set([refs["languages"][language_names[index % len(language_names)]], refs["languages"]["English"]])

            project_title = f"{specialty.name} applied study"
            legacy_project_title = f"[DEMO] Student portfolio project {index:02d}"
            project = StudentProject.objects.filter(student=profile).filter(
                Q(title=project_title) | Q(title=legacy_project_title)
            ).first()
            project_created = project is None
            if project_created:
                project = StudentProject.objects.create(
                    student=profile,
                    title=project_title,
                    description=f"Completed a focused {specialty.name.lower()} study, recording design decisions, test results, and opportunities for further work.",
                    started_on=today - timedelta(days=240 + index),
                    completed_on=today - timedelta(days=120 + index),
                )
            else:
                project.title = project_title
                project.description = f"Completed a focused {specialty.name.lower()} study, recording design decisions, test results, and opportunities for further work."
                project.url = ""
                project.started_on = today - timedelta(days=240 + index)
                project.completed_on = today - timedelta(days=120 + index)
                project.save()
            self.record("StudentProject", project, project_created)
            experience_title = "Student society project contributor"
            experience = StudentExperience.objects.filter(student=profile).filter(
                Q(title=experience_title, organization_name="Campus Technology Society")
                | Q(title=f"[DEMO] Engineering club contributor {index:02d}")
            ).first()
            exp_created = experience is None
            if exp_created:
                experience = StudentExperience.objects.create(
                    student=profile,
                    title=experience_title,
                    organization_name="Campus Technology Society",
                    description=f"Helped organize peer learning sessions and worked with other students on small {specialty.name.lower()} projects.",
                    started_on=today - timedelta(days=365),
                    is_current=True,
                )
            else:
                experience.title = experience_title
                experience.organization_name = "Campus Technology Society"
                experience.description = f"Helped organize peer learning sessions and worked with other students on small {specialty.name.lower()} projects."
                experience.started_on = today - timedelta(days=365)
                experience.is_current = True
                experience.save()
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
                        "cover_letter": f"I am interested in applying my studies to the {opportunity.title.lower()} placement and learning from the team.",
                    },
                )
                if not created and application.cover_letter.startswith("[DEMO]"):
                    application.cover_letter = f"I am interested in applying my studies to the {opportunity.title.lower()} placement and learning from the team."
                    application.save(update_fields=("cover_letter", "updated_at"))
                self.record("Application", application, created)
                history, history_created = ApplicationStatusHistory.objects.get_or_create(
                    application=application,
                    new_status=application.status,
                    defaults={
                        "previous_status": "",
                        "changed_by": student.user,
                        "note": "Application submitted.",
                    },
                )
                if not history_created and history.note.startswith("[DEMO]"):
                    history.note = "Application submitted."
                    history.save(update_fields=("note",))
                self.record("ApplicationStatusHistory", history, history_created)
                notification, notification_created = Notification.objects.get_or_create(
                    user=opportunity.company.user,
                    dedupe_key=f"demo-application:{application.pk}",
                    defaults={
                        "title": "New application received",
                        "message": f"{student.user.get_full_name()} applied for {opportunity.title}.",
                        "category": "APPLICATION",
                        "target_url": f"/applications/{application.pk}/",
                    },
                )
                if not notification_created:
                    notification.title = "New application received"
                    notification.message = f"{student.user.get_full_name()} applied for {opportunity.title}."
                    notification.save(update_fields=("title", "message"))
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
                defaults={"granted": True, "policy_version": "placement-consent-v1", "granted_at": now},
            )
            self.record("PlacementConsent", consent, consent_created)
            if not consent_created and consent.policy_version == "DEMO-SEED-v1":
                consent.policy_version = "placement-consent-v1"
                consent.save(update_fields=("policy_version",))
            history = ConsentHistory.objects.filter(consent=consent, granted=True).first()
            history_created = history is None
            if history_created:
                history = ConsentHistory.objects.create(
                    consent=consent,
                    granted=True,
                    policy_version="placement-consent-v1",
                )
            elif history.policy_version == "DEMO-SEED-v1":
                history.policy_version = "placement-consent-v1"
                history.save(update_fields=("policy_version",))
            self.record("ConsentHistory", history, history_created)
            placement, placement_created = Placement.objects.get_or_create(
                student=student,
                university=university,
                opportunity=application.opportunity,
                defaults={
                    "company": application.opportunity.company,
                    "title": application.opportunity.title,
                    "starts_on": today - timedelta(days=5),
                    "ends_on": today + timedelta(days=55),
                    "status": Placement.Status.IN_PROGRESS,
                },
            )
            if not placement_created and placement.title.startswith("[DEMO]"):
                placement.title = application.opportunity.title
                placement.save(update_fields=("title",))
            self.record("Placement", placement, placement_created)
            placed_students.add(student.pk)

        for index, (university, representative) in enumerate(universities):
            for offset in range(2):
                opportunity = opportunities[(index * 3 + offset) % len(opportunities)]
                announcement_title = (
                    "Internship opportunities and application dates"
                    if offset == 0 else "Career services: preparing a strong application"
                )
                legacy_title = f"[DEMO] Internship briefing {index + 1:02d}-{offset + 1}"
                announcement = UniversityAnnouncement.objects.filter(university=university).filter(
                    Q(title=announcement_title) | Q(title=legacy_title)
                ).first()
                announcement_created = announcement is None
                announcement_content = (
                    f"Students can review current internship and final-year project opportunities, including {opportunity.title}. "
                    "Check each closing date and prepare application materials ahead of time."
                    if offset == 0 else
                    "Career services will offer guidance on presenting academic projects, describing relevant skills, and preparing for interviews. "
                    "Students at every stage of their search are welcome to take part."
                )
                if announcement_created:
                    announcement = UniversityAnnouncement.objects.create(
                        university=university,
                        title=announcement_title,
                        author=representative,
                        content=announcement_content,
                        status=UniversityAnnouncement.Status.PUBLISHED,
                        published_at=now - timedelta(days=offset + 1),
                    )
                else:
                    announcement.title = announcement_title
                    announcement.author = representative
                    announcement.content = announcement_content
                    announcement.status = UniversityAnnouncement.Status.PUBLISHED
                    announcement.save()
                self.record("UniversityAnnouncement", announcement, announcement_created)
                recommendation, recommendation_created = UniversityOpportunityRecommendation.objects.get_or_create(
                    university=university,
                    opportunity=opportunity,
                    defaults={"recommended_by": representative, "note": "Relevant to students exploring this field and placement type."},
                )
                if not recommendation_created:
                    recommendation.note = "Relevant to students exploring this field and placement type."
                    recommendation.save(update_fields=("note",))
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
                        "comment": "Reviewed against the opportunity details provided by the company.",
                        "reviewed_at": now,
                    },
                )
                if not validation_created and validation.comment.startswith("[DEMO]"):
                    validation.comment = "Reviewed against the opportunity details provided by the company."
                    validation.save(update_fields=("comment",))
                self.record("UniversityOpportunityValidation", validation, validation_created)

            for company in companies[index::3][:2]:
                partnership, partnership_created = UniversityCompanyPartnership.objects.get_or_create(
                    university=university,
                    company=company,
                    defaults={
                        "agreement_reference": f"ST-UNI{index + 1:02d}-CO{company.pk:04d}",
                        "starts_on": today - timedelta(days=30),
                        "ends_on": today + timedelta(days=335),
                        "active": True,
                    },
                )
                if not partnership_created and partnership.agreement_reference.startswith("DEMO-AGREEMENT-"):
                    partnership.agreement_reference = f"ST-UNI{index + 1:02d}-CO{company.pk:04d}"
                    partnership.save(update_fields=("agreement_reference",))
                self.record("UniversityCompanyPartnership", partnership, partnership_created)

            affiliated_students = [student for student in students if student.university_id == university.pk]
            for student in affiliated_students:
                notification, created = Notification.objects.get_or_create(
                    user=student.user,
                    dedupe_key=f"demo-university:{university.pk}:user:{student.user_id}",
                    defaults={
                        "title": "University opportunity update",
                        "message": f"Your university shared an update about current career opportunities.",
                        "category": "UNIVERSITY_ANNOUNCEMENT",
                        "target_url": "/student",
                    },
                )
                if not created:
                    notification.title = "University opportunity update"
                    notification.message = "Your university shared an update about current career opportunities."
                    notification.save(update_fields=("title", "message"))
                self.record("Notification", notification, created)
