from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("complaints", "0020_residentprofile_unique_house_address")]

    operations = [
        migrations.CreateModel(
            name="SecurityRateLimit",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("key", models.CharField(max_length=64, unique=True)),
                ("window_started_at", models.DateTimeField()),
                ("attempts", models.PositiveSmallIntegerField(default=0)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
        ),
    ]
