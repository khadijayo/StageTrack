# StageTrack Email Functionality Report

Date: 2026-12-24

## Changes made

- Removed email verification, resend verification, password reset request, and password reset confirmation API routes, views, serializers, throttling, and token/email helper code.
- Registration now sets `email_verified=True` and has no `on_commit` email callback. Login continues to use email and password and no longer blocks legacy unverified accounts.
- Added `accounts.0003_disable_email_verification`, a data-only migration that marks existing accounts verified. It does not delete accounts or alter addresses/passwords. The existing field and its earlier migration are retained.
- Removed verification and reset screens and frontend API calls. Registration now returns users to login with an account-created notice. The login page links to a static explanation that email recovery is unavailable; it does not submit or claim to send anything.
- Kept authenticated password changes, password validation/hashing, JWT login/refresh/logout, account email addresses, role checks, and in-app notifications.
- The deadline reminder management command only creates in-app notifications; it contains no email call and remains available for that purpose.

## Configuration

SMTP values are not needed to start the app or run normal account, notification, or workflow requests. The optional Django settings remain available for future email use: `EMAIL_BACKEND`, `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `EMAIL_USE_TLS`, `EMAIL_USE_SSL`, and `DEFAULT_FROM_EMAIL`. `FRONTEND_URL` was previously used to build email links and is now unused by current application code. No `.env` values were read or changed.

## Files changed

- Backend: `accounts/views.py`, `accounts/serializers.py`, `accounts/urls.py`, `accounts/throttles.py`, removed `accounts/email_services.py`, added `accounts/migrations/0003_disable_email_verification.py`, and updated `accounts/tests.py` and `organizations/tests.py`.
- Frontend: `src/App.jsx`, `src/api/endpoints.js`, `src/pages/AccountEmailPages.jsx`, `src/pages/LoginPage.jsx`, `src/pages/RegisterPage.jsx`, and `src/pages/SettingsPage.jsx`.
- Report: `EMAIL_FUNCTIONALITY_REPORT.md`.

## Verification

- Django suite (`python manage.py test --settings=config.test_settings`): **33 passed, 0 failed, 0 skipped**. This includes student/company/university/representative registration and login, password changes, token/logout behavior, notification behavior, and checks that removed recovery routes return 404.
- Django system check: passed, no issues.
- Migration drift check (`makemigrations --check --dry-run`): passed, no model changes pending.
- Frontend production build (`npm run build`): passed.
- A locmem email-backend regression test confirmed student registration plus in-app notification creation leaves the mail outbox empty.

## Remaining SMTP or domain needs

None for the current supported workflows. Email-based password recovery and verification must remain unavailable until a delivery service is configured and those workflows are intentionally reintroduced. Login still uses the user's email address but does not send email.
