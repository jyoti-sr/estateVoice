from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("complaints", "0007_estate_communityissue_estate_complaint_estate_and_more"),
    ]

    operations = [
        migrations.AddField(
            model_name="communityissue",
            name="image",
            field=models.ImageField(blank=True, null=True, upload_to="community_issues/"),
        ),
    ]
