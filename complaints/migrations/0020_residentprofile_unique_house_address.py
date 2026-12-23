from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("complaints", "0019_alter_residentprofile_house_lane_choices")]

    operations = [
        migrations.AddConstraint(
            model_name="residentprofile",
            constraint=models.UniqueConstraint(
                condition=models.Q(("house_lane__gt", "")),
                fields=("house_lane", "house_number"),
                name="one_account_per_house_address",
            ),
        ),
    ]
