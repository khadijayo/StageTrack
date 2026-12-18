# StageTrack backend

This is the Django REST API for the separate StageTrack frontend. The code uses Django 5.2, DRF, PostgreSQL, JWT authentication, django-filter, and drf-spectacular.

## Data model at a glance

- `accounts.User` is the shared login identity. Email is unique and is the login identifier. `role` is `STUDENT`, `COMPANY`, or `UNIVERSITY`.
- `profiles.StudentProfile`, `organizations.CompanyProfile`, and `organizations.UniversityProfile` hold role-specific information in one-to-one relationships with the user.
- `taxonomy` contains reusable countries, skills, specialties, degree levels, languages, and industries.
- A company owns its opportunities. Opportunities connect to taxonomy and eligible universities/countries through many-to-many relationships.
- A student applies to an opportunity through `applications.Application`. A database unique constraint prevents duplicate applications. Status changes are recorded in `ApplicationStatusHistory`.
- Student saves are represented by `opportunities.SavedOpportunity`, also with a unique constraint.
- University/company partnerships are explicit records and remain independent of organization verification.
- `placements` separates placement records and auditable student consent from application records. University placement views include only students with active placement consent.

## Configure and run

The project reads environment values from `backend/.env`. It expects `SECRET_KEY`, `DEBUG`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, and `DB_PORT`. Optional values are `ALLOWED_HOSTS` and comma-separated `CORS_ALLOWED_ORIGINS`.

From PowerShell:

```powershell
cd C:\Users\abdel\OneDrive\Documents\stageTrack\backend
.\venv\Scripts\Activate.ps1
python manage.py check
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

The custom user model must remain configured before creating its first migration. Do not reset migrations or use database flush commands on a database containing data.

## Verify locally

Fast SQLite test suite:

```powershell
python manage.py test --settings=config.test_settings
python manage.py check
python manage.py makemigrations --check --dry-run
```

PostgreSQL integration tests use a separate loopback-only settings module and Django's managed test database (`test_stagetrack_test`). The test role must have PostgreSQL `CREATEDB` permission. Credentials are read from `STAGETRACK_TEST_DB_USER`, `STAGETRACK_TEST_DB_PASSWORD`, `STAGETRACK_TEST_DB_HOST`, and `STAGETRACK_TEST_DB_PORT`, falling back to the local `DB_*` variables. Do not point these settings at Render or a production host.

```powershell
$env:STAGETRACK_TEST_DB_HOST = "127.0.0.1"
python manage.py check --settings=config.postgres_test_settings
python manage.py makemigrations --check --dry-run --settings=config.postgres_test_settings
python manage.py test --settings=config.postgres_test_settings
```

The dedicated `STAGETRACK_TEST_DB_*` credentials should be set in the shell or `.env` when using a test-only PostgreSQL role. If omitted, the integration-test settings fall back to local `DB_*` credentials; the fallback role must also have `CREATEDB`.

The API schema is available at `/api/schema/`, with Swagger UI at `/api/docs/`.

## API route groups

- `/api/v1/auth/`: role registration, email/password login, JWT refresh, authenticated user.
- `/api/v1/opportunities/`: public search/detail, eligibility, skill match, apply, saved offers.
- `/api/v1/companies/` and `/api/v1/universities/`: public directories, current organization profile, company offers/applicants, university recommendations, placements, partners, and dashboards.
- `/api/v1/students/`: current profile, CV upload, projects, experience, saved offers, applications, and dashboard.
- `/api/v1/applications/`: application detail, company status updates, student withdrawal.
- `/api/v1/countries/`, `/api/v1/specialties/`, `/api/v1/skills/`, `/api/v1/degrees/`, `/api/v1/languages/`, `/api/v1/industries/`: public reference lists.
- `/api/v1/notifications/`: current user's notifications and read state.

Public opportunity queries include only published opportunities whose deadlines have not passed. Student and company application queries are restricted to records they own. The skill match is a plain overlap percentage, not an automated selection score.

## Deadline reminders

The management command `python manage.py send_deadline_reminders --days 3` creates notifications for applicants, students who saved an offer, and its company when an opportunity deadline is approaching. Run it daily through Windows Task Scheduler or the deployment platform's scheduler.
