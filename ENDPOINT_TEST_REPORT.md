# StageTrack Endpoint Audit and Test Report

Audit date: 2026-12-23. Scope: backend URL configuration, DRF views/serializers/permissions, configured schema, current frontend API endpoint declarations, and automated tests in the repository.

## Results

- SQLite isolated test suite: **29 passed, 0 failed, 0 skipped** (`python manage.py test --settings=config.test_settings`). This is not evidence of PostgreSQL compatibility.
- Django system check: passed with no issues.
- Migration drift check: passed (`makemigrations --check --dry-run`; no changes detected).
- OpenAPI generation/validation: **0 errors**, with one non-fatal duplicate `status` enum naming warning.
- PostgreSQL test run: **blocked before test execution**. Django found 29 tests but the local PostgreSQL role could not create the dedicated test database (`permission denied to create database`). No PostgreSQL tests ran and PostgreSQL compatibility is unverified.
- No production database was contacted or changed. No production environment variables were changed.
- No bug was established by the checks above that justified a code change. No API behavior was modified during this audit.

## Database and configuration

`config/settings.py` uses PostgreSQL in normal local development, reading either `DATABASE_URL` or individual `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, and `DB_PORT` environment values. In production it requires `DATABASE_URL` and enables SSL through `dj-database-url`. The production database is PostgreSQL on Render per project configuration. `config/test_settings.py` deliberately replaces the database with in-memory SQLite for fast isolated tests. `config/postgres_test_settings.py` is a separate PostgreSQL integration configuration; it requires a loopback host and asks Django to create/drop `test_stagetrack_test`, using test credential environment variables (with local DB variable fallbacks). The PostgreSQL attempt used the maintenance database only for Django's test DB lifecycle and failed at database creation.

No `.env.example` was found in the backend file inventory. The report does not include or read secret values. Add a secrets-free example file if onboarding documentation needs to enumerate these settings; this was not required to run the audit.

## Endpoint inventory

`/api/schema/`, `/api/docs/`, and `/api/redoc/` provide the OpenAPI schema and documentation. Methods below are the implemented HTTP methods. JWT is the configured authenticated API mechanism; public routes allow anonymous access. Role names refer to the application's student, company, university, and Django admin/staff roles. University representative workflows require verified affiliation where stated.

| Route(s) | Methods | Access |
|---|---|---|
| `/api/v1/auth/register/student/`, `register/company/`, `register/university/`, `register/university-representative/` | POST | Public; creates the named role/profile (representative approval is pending) |
| `/api/v1/auth/login/`, `/token/refresh/` | POST | Public credentials/refresh token; login is email based and requires verified email |
| `/api/v1/auth/me/` | GET; `/logout/`, `/password/change/` | GET/POST | Any authenticated user |
| `/api/v1/auth/email/verify/`, `/email/verification/resend/`, `/password/reset/`, `/password/reset/confirm/` | POST | Public; email endpoints rate limited |
| `/api/v1/countries/`, `/specialties/`, `/skills/`, `/degrees/`, `/languages/`, `/industries/` | GET | Public reference data |
| `/api/v1/companies/`, `/companies/<id>/`, `/universities/`, `/universities/<id>/` | GET | Public organization discovery/details |
| `/api/v1/companies/me/` | GET, PUT, PATCH | Authenticated company owner |
| `/api/v1/companies/me/dashboard/`, `/companies/me/applicants/` | GET | Authenticated company |
| `/api/v1/companies/me/opportunities/`, `/<id>/` | GET, POST; GET, PUT, PATCH, DELETE | Authenticated company; queryset owner-scoped |
| `/api/v1/companies/me/opportunities/<id>/university-validations/` | POST | Authenticated company owning the offer |
| `/api/v1/universities/me/` | GET, PUT, PATCH | Authenticated university account with affiliation |
| `/api/v1/universities/me/dashboard/`, `/partner-companies/`, `/representatives/`, `/placements/` | GET | Authenticated university |
| `/api/v1/universities/me/recommended-opportunities/` | GET, POST | Authenticated verified university representative |
| `/api/v1/universities/me/announcements/` | GET, POST; `/<id>/` GET, PUT, PATCH, DELETE; `/<id>/publish/` POST | Authenticated university representative; announcement queryset scoped to affiliation |
| `/api/v1/universities/me/validations/` | GET; `/<id>/` PATCH | Authenticated verified representative; own university validations |
| `/api/v1/universities/me/reposts/` | GET, POST; `/<id>/` DELETE | Authenticated verified representative; own university reposts |
| `/api/v1/admin/universities/<id>/verification/`, `/admin/university-representatives/<id>/` | PATCH; GET on representative collection | Django `IsAdminUser` (staff) |
| `/api/v1/opportunities/`, `/<id>/` | GET | Public discovery and detail |
| `/api/v1/opportunities/<id>/eligibility/`, `/skill-match/` | GET | Authenticated student |
| `/api/v1/opportunities/<id>/apply/` | POST | Authenticated student |
| `/api/v1/opportunities/saved/`, `/saved/<id>/` | GET, POST; DELETE | Authenticated student; saved rows user-scoped |
| `/api/v1/students/me/` | GET, PUT, PATCH | Authenticated student; own profile |
| `/api/v1/students/me/dashboard/`, `/cv/`, `/applications/`, `/university-announcements/`, `/university-reposts/` | GET except CV POST | Authenticated student |
| `/api/v1/students/me/projects/`, `/experiences/` | GET, POST; detail `/<id>/` GET, PUT, PATCH, DELETE | Authenticated student; child records owner-scoped |
| `/api/v1/applications/<id>/` | GET | Authenticated owning student or owning company |
| `/api/v1/applications/<id>/status/`, `/withdraw/` | PATCH; POST | Authenticated owning company; authenticated owning student respectively |
| `/api/v1/notifications/`, `/unread-count/` | GET | Authenticated user; own notifications |
| `/api/v1/notifications/read-all/` | POST; `/<id>/read/` | POST; PATCH | Authenticated user; own notifications |
| `/api/v1/me/placements/`, `/me/consents/` | GET; GET, POST | Authenticated student; own placements/consents |
| `/api/v1/me/consents/<id>/revoke/` | POST | Authenticated owning student |
| `/api/v1/university/placements/` | GET | Authenticated university; placement access governed by consent |

## Tests executed and coverage limits

The complete current Django suite includes authentication and registration, email verification and recovery, student profile/dashboard/project/experience ownership, public opportunity discovery/filtering/eligibility, company opportunity ownership, university representative/announcement/validation/repost flows, applications, notifications, and placements/consent. All 29 tests passed under isolated SQLite settings. The full suite's exact test output is recorded above; test methods are in the app `tests.py` files.

This suite is not an exhaustive request-by-request contract test for every listed route/method. In particular, it does not individually exercise every registration invalid-payload branch, every company/university profile/dashboard read/write method, all admin review paths, every student CV/announcement/repost response, all CRUD verbs for announcement/project/experience, every taxonomy endpoint's response contract, each JWT refresh edge case, and every documented error response. These remain candidates for expanded automated coverage. The report therefore does not state that every endpoint has an individually proven successful and negative test.

The PostgreSQL command discovered 29 tests but ran **0** because test database creation failed on local PostgreSQL permissions. Grant the dedicated local test role `CREATEDB` (or provide a loopback test role that has it), then rerun `python manage.py test --settings=config.postgres_test_settings`. No remote host is allowed by that settings module. PostgreSQL version was not recorded because test DB setup failed before the backend test connection was established; claiming a version or pass would be inaccurate.

## Schema and frontend compatibility

`drf-spectacular` generated and validated the schema with zero errors. It emitted one non-fatal enum-name collision warning for multiple fields named `status`; the schema generator resolves one as `Status3abEnum`. Swagger/schema presence is not treated as proof an endpoint works.

Frontend declarations in `frontend/src/api/endpoints.js` were compared with Django route configuration. All declared URLs/methods inspected map to backend routes, including the company validation action and student placement/consent paths. Frontend helpers do not currently expose every backend capability (for example representative review/admin endpoints and some detail/update verbs); these are omissions in client helper coverage rather than mismatched URLs. This was a static comparison, not a browser-to-deployed-service test. No unrelated frontend changes were made.

## Remaining issues, prioritized

1. **High — PostgreSQL integration remains unverified.** Resolve local test-role `CREATEDB` permission, rerun the suite against the isolated configuration, and record the PostgreSQL version and results.
2. **Medium — endpoint-level test coverage is incomplete.** Add focused tests for uncovered route/method/error branches listed above, especially admin review, profile/org update, CV upload, and announcement/project/experience CRUD.
3. **Low — OpenAPI warning.** Set `ENUM_NAME_OVERRIDES` for duplicated status choice sets if stable generated enum names are important to clients.
4. **Low — environment setup documentation.** Backend has no `.env.example`; a sanitized template can document required local/Render variable names without values.

## Manual testing still needed

No live Render endpoint or production credentials were used. Manual verification is still needed for real email delivery, deployed CORS/host settings, actual Render PostgreSQL behavior after integration tests can run, uploaded CV storage/download behavior in the deployment environment, and role-appropriate flows against a staging deployment.
