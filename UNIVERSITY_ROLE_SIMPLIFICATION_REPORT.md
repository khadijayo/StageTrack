# University Account Role Simplification

Date: 2026-12-24

## Implementation

- The only university-facing login role is now `UNIVERSITY_REPRESENTATIVE`. The separate `UNIVERSITY` role, registration serializer, view, route, and frontend API method/tab have been removed.
- A representative can register a new University organization with name/country and optional profile details, or join an existing University organization. In either case a `UniversityRepresentative` relationship links the account to the organization.
- University dashboard, profile, announcements, validations, recommendations, partnerships, placements, and university routes now authorize the representative role. Existing scoped querysets continue to bind records to the representative's associated university; verified-only operations still require verified university and representative status.
- Student and company role flows remain intact.

## Existing data and migration

The migrations show that existing University organization owners already receive a `UniversityRepresentative` record (`organizations.0002...`). The new migration, `accounts.0004_university_representative_role`, widens `User.role` to 25 characters and changes every legacy `UNIVERSITY` role value to `UNIVERSITY_REPRESENTATIVE` in place. It does not delete users, University organizations, representative records, or related data. Since both records and their foreign keys remain, account IDs and ownership links are preserved.

No deployed or potentially production-connected database was queried. The migration handles existing role values without needing production credentials. If a legacy University-role account has no associated University/representative row, the account is still preserved and converted, but university-scoped API permissions deny access until an administrator assigns its affiliation. Such orphan records should be counted and reconciled during the normal deployment migration window.

## Files changed

- Backend: `accounts/models.py`, `accounts/permissions.py`, `accounts/serializers.py`, `accounts/views.py`, `accounts/urls.py`, `accounts/migrations/0004_university_representative_role.py`, `accounts/tests.py`, `organizations/views.py` / `organizations/tests.py`, `opportunities/views.py`, and `placements/views.py` / `placements/tests.py`.
- Frontend: `src/App.jsx`, `src/api/endpoints.js`, `src/components/AppShell.jsx`, `src/components/ProtectedRoute.jsx`, `src/context/AuthContext.jsx`, `src/i18n/translations.js`, and `src/pages/RegisterPage.jsx`.
- Report: `UNIVERSITY_ROLE_SIMPLIFICATION_REPORT.md`.

## Verification

- Django tests using isolated SQLite test settings: **35 passed, 0 failed, 0 skipped**.
- Django system check: passed.
- Migration drift check: passed (`makemigrations --check --dry-run`, no changes detected).
- Frontend production build: passed.
- OpenAPI schema validation: zero errors; one existing non-fatal duplicate `status` enum naming warning.
- Tests cover new university representative registration and login, joining an existing university, legacy role conversion with relationship preservation, university dashboard/profile access, announcement and opportunity workflows, and university-scoped ownership. Existing student/company tests also pass.

## Remaining items

- Actual legacy account and orphan counts are unknown because no live database was queried. Review those counts using a safe read-only pre-deployment process if orphan-affiliation reconciliation is needed.
- Run the migration against the intended staging/production database through the normal release process; no deployment or production migration was run here.
