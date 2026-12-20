from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("complaints", "0009_residentprofile"),
    ]

    operations = [
        migrations.AddField(
            model_name="residentprofile",
            name="house_lane",
            field=models.CharField(
                blank=True,
                choices=[
                    ("parkland_park", "Parkland Park"),
                    ("parkland_garden", "Parkland Garden"),
                ],
                max_length=50,
            ),
        ),
    ]
