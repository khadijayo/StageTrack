# StageTrack API test report

## Current run

- Command: `python manage.py test --settings=config.test_settings`
- Result: **27 passed, 0 failed**, isolated in-memory SQLite. Django's test runner applied all project migrations to its temporary test database and removed it afterward.
- `python manage.py check --settings=config.test_settings`: passed, no issues.
- `python manage.py makemigrations --check --dry-run --settings=config.test_settings`: passed, no changes detected.
- `python manage.py spectacular --validate --settings=config.test_settings --file NUL`: 0 schema errors, 1 non-fatal enum naming warning. drf-spectacular disambiguates the shared `status` choice name as `Status3abEnum`.
- Frontend `npm run build`: passed after correcting the representative registration and university dashboard JSX.

## Test coverage by module

| Module | Tests | Behaviors exercised |
|---|---:|---|
| `accounts.tests` | 9 | Student/company/university registration, email login/current user, password change, logout and refresh revocation, email verification/login gate/token replay, password reset email/confirmation, generic resend response. |
| `organizations.tests` | 5 | Additional rep registration and pending state, admin verification queue, announcement draft/publish and university-scoped delivery, validation request ownership and decision/rejection reason, repost uniqueness/removal/source preservation, company profile/opportunity ownership. |
| `opportunities.tests` | 4 | Public listing, eligibility/skill-match service behavior, closed offer eligibility, search/company/location/duration/publication filters. |
| `applications.tests` | 3 | Apply once, duplicate rejection, company status transition, role restriction, cross-company application detail isolation. |
| `notifications.tests` | 2 | Unread count, own notification read, cross-user privacy, read-all privacy, dedupe constraint. |
| `placements.tests` | 2 | Student placement privacy, consent-gated university placement view, own-consent revocation. |
| `profiles.tests` | 2 | Student profile update scope, project/experience ownership. |

## Important untested routes and cases

The suite is broader than the previous run but is not complete endpoint-by-endpoint coverage. Remaining cases include successful/invalid refresh-token behavior beyond revoked-token testing, duplicate account email, CV upload validation, project/experience update/delete by owner, taxonomy lists, public company/university directories and dashboards, university partner/recommendation API routes, notification pagination and repeat read-all behavior, application documents/withdrawal/full transition matrix, invalid opportunity IDs/bodies, admin authorization failure, announcement attachment edge cases, rate-limit thresholds, and Swagger UI browser interaction. These are not claimed as tested.

## PostgreSQL

The PostgreSQL suite was attempted with `python manage.py test --settings=config.postgres_test_settings`. Django discovered 27 tests but ran **0** because the local role received `permission denied to create database` for the dedicated test database. PostgreSQL system checks and migration drift checks passed, but PostgreSQL migrations and test behavior remain unverified. See `POSTGRESQL_TEST_REPORT.md`.
