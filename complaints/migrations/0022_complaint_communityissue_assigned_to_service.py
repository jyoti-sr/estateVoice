from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("complaints", "0021_securityratelimit")]

    operations = [
        migrations.AddField(
            model_name="complaint",
            name="assigned_to_service",
            field=models.CharField(blank=True, default="", max_length=40),
        ),
        migrations.AddField(
            model_name="communityissue",
            name="assigned_to_service",
            field=models.CharField(blank=True, default="", max_length=40),
        ),
    ]
