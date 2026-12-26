from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [("complaints", "0022_complaint_communityissue_assigned_to_service")]

    operations = [
        migrations.RemoveField(model_name="complaint", name="assigned_to_service"),
        migrations.RemoveField(model_name="communityissue", name="assigned_to_service"),
    ]
