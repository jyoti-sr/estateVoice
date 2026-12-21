import logging

from django.db import migrations, models


logger = logging.getLogger(__name__)


def rename_management_to_director(apps, schema_editor):
    EstateMembership = apps.get_model("complaints", "EstateMembership")
    renamed_roles = EstateMembership.objects.filter(role="management").update(role="director")

    Group = apps.get_model("auth", "Group")
    old_group = Group.objects.filter(name="Management").first()
    if old_group:
        director_group, _ = Group.objects.get_or_create(name="Director")
        director_group.user_set.add(*old_group.user_set.all())
        director_group.permissions.add(*old_group.permissions.all())
        old_group.delete()
        logger.info("event=director_group_migrated renamed_roles=%s", renamed_roles)
    else:
        logger.info("event=director_role_migration_completed renamed_roles=%s group_migrated=false", renamed_roles)


def rename_director_to_management(apps, schema_editor):
    EstateMembership = apps.get_model("complaints", "EstateMembership")
    renamed_roles = EstateMembership.objects.filter(role="director").update(role="management")

    Group = apps.get_model("auth", "Group")
    director_group = Group.objects.filter(name="Director").first()
    if director_group:
        management_group, _ = Group.objects.get_or_create(name="Management")
        management_group.user_set.add(*director_group.user_set.all())
        management_group.permissions.add(*director_group.permissions.all())
        director_group.delete()
        logger.info("event=director_group_rollback renamed_roles=%s", renamed_roles)
    else:
        logger.info("event=director_role_rollback_completed renamed_roles=%s group_migrated=false", renamed_roles)


class Migration(migrations.Migration):

    dependencies = [
        ('complaints', '0011_residentprofile_privacy_consent_at_and_more'),
    ]

    operations = [
        migrations.AlterField(
            model_name='estatemembership',
            name='role',
            field=models.CharField(choices=[('resident', 'Resident'), ('director', 'Director')], default='resident', max_length=12),
        ),
        migrations.RunPython(rename_management_to_director, rename_director_to_management),
    ]
