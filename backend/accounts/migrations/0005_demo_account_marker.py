from django.db import migrations, models


def mark_existing_seed_accounts(apps, schema_editor):
    User = apps.get_model("accounts", "User")
    addresses = [
        *(f"company{number:02d}@demo.invalid" for number in range(1, 13)),
        *(f"university{number:02d}@demo.invalid" for number in range(1, 9)),
        *(f"student{number:02d}@demo.invalid" for number in range(1, 19)),
    ]
    User.objects.using(schema_editor.connection.alias).filter(
        email__in=addresses,
        first_name__startswith="Demo",
    ).update(is_demo_account=True)


class Migration(migrations.Migration):
    dependencies = [("accounts", "0004_university_representative_role")]

    operations = [
        migrations.AddField(
            model_name="user",
            name="is_demo_account",
            field=models.BooleanField(db_index=True, default=False),
        ),
        migrations.RunPython(mark_existing_seed_accounts, migrations.RunPython.noop),
    ]
