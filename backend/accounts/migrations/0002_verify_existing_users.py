from django.db import migrations


def verify_existing(apps, schema_editor):
    """Accounts created before email verification existed are treated as confirmed,
    so they aren't suddenly locked out of enrolling and paying."""
    apps.get_model("accounts", "User").objects.filter(email_verified=False).update(email_verified=True)


class Migration(migrations.Migration):
    dependencies = [("accounts", "0001_initial")]

    operations = [migrations.RunPython(verify_existing, migrations.RunPython.noop)]
