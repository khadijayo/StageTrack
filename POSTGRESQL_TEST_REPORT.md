# StageTrack PostgreSQL compatibility and test report

## Database configuration findings

- `backend/config/settings.py` loads `backend/.env`. In production, it requires `DATABASE_URL` and parses it as a PostgreSQL connection. Outside production, a configured `DATABASE_URL` takes precedence; otherwise local development uses PostgreSQL with `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, and `DB_PORT`.
- `backend/config/test_settings.py` deliberately overrides the default database with in-memory SQLite. This allowed the existing API test suite to run without PostgreSQL database-creation privileges.
- PostgreSQL is installed locally and its service is running. The server reports **PostgreSQL 18.1**. The local application role can connect to the `postgres` maintenance database, but PostgreSQL reports that this role does **not** have `CREATEDB` privilege.
- There is no `.env.example` in the backend. The existing `.env` was not copied or modified, and credential values were not included in this report.
- Model/database scan found ordinary relational fields, unique constraints/indexes, and one Django `JSONField` (`Opportunity.required_documents`). Django supports `JSONField` on PostgreSQL and SQLite. No PostgreSQL-only field classes, raw SQL, PostgreSQL search APIs, or database-specific migration operations were found. Query-level `.distinct()` is used in university placement filtering.
- New migrations add verified representatives, announcements, validations, reposts, notification dedupe keys, account email-verification state, a positive opportunity-duration validator, and deterministic representative ordering. The migrations were generated and applied by Django's SQLite test runner only; PostgreSQL migration application remains blocked by test database creation permission.

## PostgreSQL test configuration added

Added `backend/config/postgres_test_settings.py`, separate from both production and SQLite test settings. It:

- rejects `DJANGO_ENV=production`;
- requires a loopback host (`localhost`, `127.0.0.1`, or `::1`), preventing Render or another remote host from being targeted;
- reads test credentials from `STAGETRACK_TEST_DB_USER`, `STAGETRACK_TEST_DB_PASSWORD`, `STAGETRACK_TEST_DB_HOST`, and `STAGETRACK_TEST_DB_PORT`, with local `DB_*` fallbacks;
- configures Django to create and clean up only `test_stagetrack_test` through its normal test database lifecycle.

The configured role needs PostgreSQL `CREATEDB` permission. The final integration attempt failed at test database creation with `permission denied to create database`. Django reported 27 tests discovered, but **0 tests ran**. The test database was not created, and no database was migrated or dropped by the failed run.

## Commands and results

| Command | Result |
|---|---|
| `python manage.py check --settings=config.postgres_test_settings` | Passed; no issues. |
| `python manage.py makemigrations --check --dry-run --settings=config.postgres_test_settings` | Passed; no model changes detected. It connected only to the local `postgres` maintenance database for migration-history checking. |
| `python manage.py test --settings=config.postgres_test_settings` | Blocked before tests: PostgreSQL role lacks permission to create the dedicated test database. |
| `python manage.py test --settings=config.test_settings` | 27 passed on in-memory SQLite, including new university management workflows. This is not evidence of PostgreSQL test success. |
| `python manage.py test --settings=config.postgres_test_settings` | Blocked before tests: `permission denied to create database`; 27 discovered, 0 ran. |
| PostgreSQL migration application | Not run: Django could not create the isolated test database, so it could not apply migrations there. No `migrate` command was run against the development or production database. |

The SQLite suite also covers representative verification, university announcements/validation/reposts, student-targeted notifications, profiles, placements/consent, and company opportunity ownership. The API report records remaining gaps. PostgreSQL behavior for all tests remains unverified until the suite can run against the dedicated test database.

## PostgreSQL-specific issues found

- No PostgreSQL-specific model or query incompatibility was found by source inspection.
- The only execution blocker was database-level permission: the local application role cannot create test databases. The Postgres settings and system checks themselves load successfully.
- Server version was verified as 18.1. The current account reports no `CREATEDB` capability.

## Remaining steps

Have the local PostgreSQL administrator provision a dedicated test role with `CREATEDB` on the local PostgreSQL server, then set `STAGETRACK_TEST_DB_USER`, `STAGETRACK_TEST_DB_PASSWORD`, and optionally `STAGETRACK_TEST_DB_HOST`/`STAGETRACK_TEST_DB_PORT` for that role. Then run:

```powershell
python manage.py check --settings=config.postgres_test_settings
python manage.py makemigrations --check --dry-run --settings=config.postgres_test_settings
python manage.py test --settings=config.postgres_test_settings
```

Do not set `DJANGO_ENV=production`, point the host at Render, or use production credentials. PostgreSQL compatibility cannot be declared fully verified until Django creates the isolated test database, applies migrations, and runs the suite successfully.
