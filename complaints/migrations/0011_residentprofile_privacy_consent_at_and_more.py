from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("complaints", "0010_residentprofile_house_lane"),
    ]

    operations = [
        migrations.AddField(
            model_name="residentprofile",
            name="privacy_consent_at",
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="residentprofile",
            name="privacy_notice_version",
            field=models.CharField(blank=True, max_length=20),
        ),
    ]
