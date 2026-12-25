import logging
import os

from django.apps import apps
from django.db.models.signals import post_migrate, pre_save
from django.dispatch import receiver


logger = logging.getLogger(__name__)


@receiver(pre_save)
def normalize_username(sender, instance, **kwargs):
    """Keep every Django user username lowercase, including Admin-created users."""
    if sender._meta.label_lower == "auth.user" and instance.username:
        instance.username = instance.username.strip().lower()


@receiver(post_migrate)
def create_environment_admin(sender, **kwargs):
    """Create the initial admin only when explicitly enabled by environment."""
    if sender.name != "complaints" or os.getenv("DJANGO_CREATE_ADMIN", "false").lower() != "true":
        return

    username = os.getenv("DJANGO_ADMIN_USERNAME", "").strip().lower()
    email = os.getenv("DJANGO_ADMIN_EMAIL", "").strip().lower()
    password = os.getenv("DJANGO_ADMIN_PASSWORD", "")
    if not username or not email or not password:
        logger.warning("event=admin_bootstrap_skipped reason=missing_environment_variables")
        return

    User = apps.get_model("auth", "User")
    user, created = User.objects.get_or_create(
        username=username,
        defaults={"email": email, "is_staff": True, "is_superuser": True},
    )
    if created:
        user.set_password(password)
        user.save(update_fields=["password"])
        logger.info("event=admin_bootstrap_created username=%s", username)
    elif not user.is_staff or not user.is_superuser:
        user.is_staff = True
        user.is_superuser = True
        user.save(update_fields=["is_staff", "is_superuser"])
        logger.info("event=admin_bootstrap_promoted username=%s", username)
