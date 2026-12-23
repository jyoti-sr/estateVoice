from django.db import migrations, models
from complaints.estate_addresses import LANE_CHOICES


class Migration(migrations.Migration):
    dependencies = [("complaints", "0018_communityissueupdate_activity_type")]

    operations = [
        migrations.AlterField(
            model_name="residentprofile",
            name="house_lane",
            field=models.CharField(blank=True, choices=LANE_CHOICES, max_length=50),
        ),
    ]
