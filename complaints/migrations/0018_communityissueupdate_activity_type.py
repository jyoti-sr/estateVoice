# Generated manually for the community issue edit audit trail.
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("complaints", "0017_registrationemailverification"),
    ]

    operations = [
        migrations.AddField(
            model_name="communityissueupdate",
            name="activity_type",
            field=models.CharField(
                choices=[("status", "Status update"), ("details", "Issue details updated")],
                default="status",
                max_length=12,
            ),
        ),
    ]
