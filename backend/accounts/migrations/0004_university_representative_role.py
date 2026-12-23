from django.db import migrations, models


def convert_university_users(apps, schema_editor):
    User = apps.get_model("accounts", "User")
    User.objects.using(schema_editor.connection.alias).filter(role="UNIVERSITY").update(
        role="UNIVERSITY_REPRESENTATIVE"
    )


class Migration(migrations.Migration):
    dependencies = [
        ("accounts", "0003_disable_email_verification"),
        ("organizations", "0003_alter_universityrepresentative_options"),
    ]

    operations = [
        migrations.AlterField(
            model_name="user",
            name="role",
            field=models.CharField(
                choices=[
                    ("STUDENT", "Student"),
                    ("COMPANY", "Company"),
                    ("UNIVERSITY_REPRESENTATIVE", "University representative"),
                ],
                max_length=25,
            ),
        ),
        migrations.RunPython(convert_university_users, migrations.RunPython.noop),
    ]
