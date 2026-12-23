# StageTrack backend API audit and current status

## Audit basis

Reviewed the Django apps, models, serializers, views, URL configuration, migrations, tests and supplied Stitch design. The design ZIP contains static page mockups and sample content, not a frontend API contract. This audit records both those existing screens and the new university management requirements.

## Authentication and accounts

| Feature | Methods and URL | Access | Status / notes |
|---|---|---|---|
| Student/company/university registration | `POST /api/v1/auth/register/{student,company,university}/` | Public | IMPLEMENTED. New accounts are email-unverified and receive a verification email. |
| University representative registration | `POST /api/v1/auth/register/university-representative/` | Public | IMPLEMENTED. Associates a representative with an existing university; affiliation starts PENDING. |
| Email verification / resend | `POST /api/v1/auth/email/verify/`; `POST /api/v1/auth/email/verification/resend/` | Public; one-use token or email | IMPLEMENTED. Login is blocked before email verification. |
| Login / JWT refresh | `POST /api/v1/auth/login/`; `POST /api/v1/auth/token/refresh/` | Public | IMPLEMENTED. Bearer JWT, 15 minute access lifetime, 7 day refresh lifetime, rotation and blacklist. Login is throttled. |
| Logout | `POST /api/v1/auth/logout/` | Authenticated; own refresh token | IMPLEMENTED. Rejects a refresh token belonging to another user and blacklists it. |
| Password change | `POST /api/v1/auth/password/change/` | Authenticated | IMPLEMENTED. Checks current password, validates new password, revokes existing refresh tokens. |
| Password reset | `POST /api/v1/auth/password/reset/`; `POST /api/v1/auth/password/reset/confirm/` | Public/email token | IMPLEMENTED. Generic request response, expiring token, validators, refresh revocation, throttled. SMTP configuration is required for production delivery. |
| Current identity | `GET /api/v1/auth/me/` | Authenticated | IMPLEMENTED. Exposes role, email verification and university affiliation/verification state; no role mutation. |

## University management

| Feature | Methods and URL | Access | Status / notes |
|---|---|---|---|
| Representative and organization verification | `GET /api/v1/universities/me/representatives/`; admin `GET /api/v1/admin/university-representatives/`; `PATCH /api/v1/admin/university-representatives/{id}/`; `PATCH /api/v1/admin/universities/{id}/verification/` | Own university; Django staff admin | IMPLEMENTED. Multiple reps per university. A representative and institution must both be verified before publishing/review actions. Existing profile owners are backfilled as representative rows. |
| University profile / dashboard / recommendations | `GET/PATCH/PUT /api/v1/universities/me/`; `GET /api/v1/universities/me/dashboard/`; `GET/POST /api/v1/universities/me/recommended-opportunities/` | Associated university; recommendation changes require verified affiliation | IMPLEMENTED. |
| Announcements | `GET/POST /api/v1/universities/me/announcements/`; `GET/PUT/PATCH/DELETE .../{id}/`; `POST .../{id}/publish/` | Own university; verified rep required to publish/edit/delete published item | IMPLEMENTED. Draft, title/content, author, date, optional size/extension-validated attachment, student notifications. |
| Student announcement feed | `GET /api/v1/students/me/university-announcements/` | Student | IMPLEMENTED. Published items scoped to profile university. |
| Opportunity validation request | `POST /api/v1/companies/me/opportunities/{id}/university-validations/` | Owning company | IMPLEMENTED. Validation state is separate from company publication; one request per university/opportunity. |
| University validation queue and decision | `GET /api/v1/universities/me/validations/`; `PATCH .../{id}/` | Verified representative; own university | IMPLEMENTED. Pending/approved/rejected, reviewer/time recorded, rejection reason required, affiliated student notifications on approval when opportunity is open. |
| University reposts | `GET/POST /api/v1/universities/me/reposts/`; `DELETE .../{id}/` | Verified representative; own university | IMPLEMENTED. Unique per university/opportunity; deleting a repost leaves source opportunity intact. |
| Student repost feed | `GET /api/v1/students/me/university-reposts/` | Student | IMPLEMENTED. Includes original opportunity/company plus repost metadata, scoped to profile university. |
| Partner company agreements | `GET /api/v1/universities/me/partner-companies/` | Associated university | INCOMPLETE. Existing active records can be read; no create/amend agreement workflow was specified in the current API contract. |
| Associated student affiliation | Existing `StudentProfile.university` relation | Student profile | INCOMPLETE verification. University feed access follows the university selected on a student profile; there is no separate student affiliation verification process. |

## Students, companies and opportunities

| Feature | Methods and URL | Access | Status / notes |
|---|---|---|---|
| Student profile / CV / projects / experience / dashboard | `GET/PATCH/PUT /api/v1/students/me/`; `POST .../cv/`; CRUD `.../projects/` and `.../experiences/`; `GET .../dashboard/` | Student, own profile | IMPLEMENTED. File type/size checks apply to CV. |
| Student saved offers / applications / placements / consent | `/api/v1/students/me/saved-opportunities/`, `/applications/`; `/api/v1/me/placements/`; `/api/v1/me/consents/` and revoke route | Student, own records | IMPLEMENTED. Duplicate applications/saves constrained; placements shared with universities only under active consent. |
| Company profile / dashboard / opportunities | `/api/v1/companies/me/`, `/dashboard/`, `/opportunities/` and detail CRUD | Company, own organization/offers | IMPLEMENTED. |
| Company applicants / application state | `GET /api/v1/companies/me/applicants/`; `PATCH /api/v1/applications/{id}/status/` | Owning company | IMPLEMENTED. Status transitions recorded, student notified. |
| Public company/university directories | `GET /api/v1/companies/`, `/companies/{id}/`, `/universities/`, `/universities/{id}/` | Public | IMPLEMENTED with directory search/filter. Sensitive organization contact fields omitted from public serializers. |
| Public opportunity listing/detail | `GET /api/v1/opportunities/`, `GET /api/v1/opportunities/{id}/` | Public; open/published offers | IMPLEMENTED. Search covers title/description/company/city. Filters include type, country, city, duration, arrangement, company, skills/degree/specialty and publication date. Ordering/pagination enabled. |
| Apply / eligibility / skill match / withdraw | `POST /api/v1/opportunities/{id}/apply/`; `GET .../{id}/eligibility/`, `/skill-match/`; `POST /api/v1/applications/{id}/withdraw/` | Student, own application | IMPLEMENTED. |

## Notifications, taxonomy and documentation

| Feature | Methods and URL | Access | Status / notes |
|---|---|---|---|
| Notification history/read state | `GET /api/v1/notifications/`; `PATCH /api/v1/notifications/{id}/read/`; `POST /api/v1/notifications/read-all/`; `GET /api/v1/notifications/unread-count/` | Authenticated, own notifications | IMPLEMENTED. Durable event deduplication constraint. No preferences model currently exists. |
| Taxonomy lists | `GET /api/v1/{countries,specialties,skills,degrees,languages,industries}/` | Public | IMPLEMENTED. |
| Swagger/OpenAPI | `GET /api/schema/`, `/api/docs/`, `/api/redoc/` | Public | IMPLEMENTED. Schema validation has no errors and one non-fatal enum naming warning. |

## Verification and remaining integration work

- The full SQLite suite passes 27 tests. It covers account verification/reset, role/ownership checks, university announcements/validation/reposts, targeted notifications, company opportunity ownership, search filters, profiles, placements/consent and application workflows. It does not cover every endpoint or every malformed-input/status-transition combination; details are in `API_TEST_REPORT.md`.
- PostgreSQL integration tests cannot create their dedicated database because the local role lacks `CREATEDB`. No PostgreSQL migration application or PostgreSQL test is claimed. See `POSTGRESQL_TEST_REPORT.md`.
- Frontend API client methods, representative registration, email verification/reset pages and a university verification notice were added. Dedicated UI pages for managing announcements, validation requests and reposts still need to be built; endpoints are documented in `backend/README.md`.
- Production email delivery requires Render environment variables for SMTP and `FRONTEND_URL`; no provider or credentials are bundled. Rate limits currently use Django's configured cache backend, which defaults to per-process local memory unless a shared backend is configured.
