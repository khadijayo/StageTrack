# StageTrack Demo Data Guide

The `seed_demo_data` management command creates fictional records for product demos. It is never invoked automatically by deployment or application startup. It uses existing models and choices, creates missing taxonomy entries, and refreshes content only for accounts marked as seed-created. It never deletes records or edits accounts that are not marked as demo accounts.

## What it creates

On an empty database apart from the country migration, the current seed set is:

| Model/data | Expected count |
|---|---:|
| Countries | 195 already provided by taxonomy migration; command verifies at least 195 and adds none |
| Degree levels | 4 |
| Specialties | 12 |
| Skills | 24 |
| Industries | 9 |
| Languages | 5 |
| Users | 38: 12 company, 8 university representative, 18 student |
| Company profiles | 12 |
| University profiles | 8 |
| University representatives | 8, verified demo affiliations |
| Opportunities | 36: 32 published and 4 drafts, with future deadlines |
| Student profiles / projects / experiences | 18 / 18 / 18 |
| Saved opportunities | 36 |
| Applications / status history | 36 / 36 |
| University announcements | 16 |
| Recommendations / reposts / validations | 16 / 16 / 16 |
| Company-university partnerships | 16 |
| Placements / demo placement consents / consent history | 6 / 6 / 6 |
| In-app notifications | 54 |

These are first-run expected counts for an otherwise empty app database. Existing matching taxonomies and seeded records are reused, so the command reports only records newly created by that invocation. A private `is_demo_account` field identifies seeded account owners; associated records can be identified through their demo-owned relationships. Account addresses use the reserved `.invalid` suffix. Organization websites are left blank until real addresses are supplied.

## Demo account login

The command creates accounts with these email patterns. These are the internal demo account identifiers; normal names and profile content are shown in the website:

- Companies: `company01@demo.invalid` through `company12@demo.invalid`
- University representatives: `university01@demo.invalid` through `university08@demo.invalid`
- Students: `student01@demo.invalid` through `student18@demo.invalid`

Set `STAGETRACK_DEMO_PASSWORD` to a strong, deliberately chosen demo-only password before the first run. The command never prints it. Re-running the command does not change existing account passwords. Use the same configured value for every demo login created by a given run.

## Run locally

First ensure Django points to your local development database and that migrations are applied. Do not run against a production `DATABASE_URL` from a local shell.

From the repository root in PowerShell, set the demo-only value for the current shell, run migrations and the command, then remove the variable:

```powershell
$env:STAGETRACK_DEMO_PASSWORD = '<choose-a-strong-demo-only-password>'
python backend/manage.py migrate --settings=config.settings
python backend/manage.py seed_demo_data --settings=config.settings
Remove-Item Env:STAGETRACK_DEMO_PASSWORD
```

The command refuses to run without `STAGETRACK_DEMO_PASSWORD`. If the database has fewer than 195 countries, apply the taxonomy country migration first.

## Run on Render

Production seeding is opt-in and requires both an explicit confirmation flag and the demo password environment variable. Deploy the code first, then open the Shell for the intended Render service and confirm the environment/database shown by Render before running anything. In the interactive Render shell, enter a password without putting its value in command history:

```bash
read -rsp 'Demo-only password: ' STAGETRACK_DEMO_PASSWORD
export STAGETRACK_DEMO_PASSWORD
echo
python manage.py migrate
python manage.py seed_demo_data --confirm-production
unset STAGETRACK_DEMO_PASSWORD
```

The production flag is required when `DJANGO_ENV=production` or when the command detects a non-loopback PostgreSQL host. The command does not change Render environment variables. Do not add the password to source control or a committed `.env` file. The output lists only per-model creation counts and never prints credentials.

If the command refuses due to an existing account at a reserved email that is not marked as demo, stop and inspect the conflict. Do not rename or repurpose that account to make the seed pass. Migration `0005_demo_account_marker` marks previously seeded accounts by their reserved address and their old `Demo` first name; it does not change account names or other profile data.

## Identify and remove demo data safely

Identify accounts by `is_demo_account=True` (and the reserved `@demo.invalid` address). Follow their organization/profile ownership and foreign keys to find related seed records. Older rows may still contain `[DEMO]` markers until the command refreshes their content. Review those rows and their foreign-key references in Django Admin or a read-only Django shell first.

Deleting a demo company or university cascades to its opportunities, agreements, announcements, reposts, and some activity. Demo opportunities may also have applications created by real accounts after the seed. Before removing anything, back up the database and check whether demo opportunities have non-demo applicants or whether any demo organization has acquired non-demo relationships. Preserve those relationships and remove only reviewed demo-owned records. There is intentionally no automatic delete option in the seed command.

## Tests

The command tests run against Django's isolated test database. They verify idempotency, non-demo account collision protection, production confirmation, valid foreign-key relationships, dashboard data, and public opportunity visibility. The command itself does not connect to or modify production unless an operator explicitly runs it there with `--confirm-production`.
