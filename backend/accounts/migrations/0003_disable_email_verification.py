from django.db import migrations


def mark_existing_accounts_verified(apps, schema_editor):
    User = apps.get_model("accounts", "User")
    User.objects.using(schema_editor.connection.alias).filter(email_verified=False).update(email_verified=True)


class Migration(migrations.Migration):
    dependencies = [("accounts", "0002_user_email_verified")]
    operations = [migrations.RunPython(mark_existing_accounts_verified, migrations.RunPython.noop)]
