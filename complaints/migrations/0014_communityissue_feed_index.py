from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("complaints", "0013_passwordresetotp")]

    operations = [
        migrations.AddIndex(
            model_name="communityissue",
            index=models.Index(fields=["estate", "published", "status", "-updated_at"], name="community_feed_idx"),
        ),
    ]
