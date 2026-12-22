from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("complaints", "0015_rename_community_feed_idx_complaints__estate__fdcbe8_idx")]

    operations = [
        migrations.AddField(
            model_name="residentprofile",
            name="requested_role",
            field=models.CharField(choices=[("resident", "Resident"), ("management", "Management"), ("director", "Director")], default="resident", max_length=12),
        ),
        migrations.AlterField(
            model_name="estatemembership",
            name="role",
            field=models.CharField(choices=[("resident", "Resident"), ("management", "Management"), ("director", "Director")], default="resident", max_length=12),
        ),
    ]
