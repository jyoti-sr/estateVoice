from django.conf import settings
import uuid

from django.db import models
from django.utils import timezone
from .estate_addresses import LANE_CHOICES


class Status(models.TextChoices):
    SUBMITTED = "submitted", "Open"
    ACKNOWLEDGED = "acknowledged", "Acknowledged"
    ASSIGNED = "assigned", "Assigned"
    IN_PROGRESS = "in_progress", "In progress"
    AWAITING_RESIDENT = "awaiting_resident", "Awaiting resident"
    ESCALATED = "escalated", "Escalated to DGM"
    RESOLVED = "resolved", "Resolved"
    CLOSED = "closed", "Closed"


class Estate(models.Model):
    name = models.CharField(max_length=150, unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class EstateMembership(models.Model):
    class Role(models.TextChoices):
        RESIDENT = "resident", "Resident"
        MANAGEMENT = "management", "Management"
        DIRECTOR = "director", "Director"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"

    estate = models.ForeignKey(Estate, on_delete=models.CASCADE, related_name="memberships")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="estate_memberships")
    role = models.CharField(max_length=12, choices=Role.choices, default=Role.RESIDENT)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["estate", "user"], name="one_membership_per_estate")]


class ResidentProfile(models.Model):
    """Account details shared by a resident across their estate memberships."""
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="resident_profile")
    requested_role = models.CharField(max_length=12, choices=EstateMembership.Role.choices, default=EstateMembership.Role.RESIDENT)
    house_lane = models.CharField(max_length=50, choices=LANE_CHOICES, blank=True)
    house_number = models.CharField(max_length=50)
    privacy_consent_at = models.DateTimeField(null=True, blank=True)
    privacy_notice_version = models.CharField(max_length=20, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["house_lane", "house_number"],
                condition=models.Q(house_lane__gt=""),
                name="one_account_per_house_address",
            ),
        ]

    def __str__(self):
        return f"{self.user.username} ({self.house_number})"


class PasswordResetOTP(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="password_reset_otps")
    code_hash = models.CharField(max_length=128)
    expires_at = models.DateTimeField()
    attempts = models.PositiveSmallIntegerField(default=0)
    used_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class RegistrationEmailVerification(models.Model):
    email = models.EmailField(unique=True)
    code_hash = models.CharField(max_length=128)
    expires_at = models.DateTimeField()
    verified_at = models.DateTimeField(null=True, blank=True)
    attempts = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)


class SecurityRateLimit(models.Model):
    """Database-backed throttle state; key is a SHA-256 digest, never raw email/IP."""
    key = models.CharField(max_length=64, unique=True)
    window_started_at = models.DateTimeField()
    attempts = models.PositiveSmallIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)


class Complaint(models.Model):
    """Private case: never displayed in the community board."""
    reference = models.CharField(max_length=20, unique=True, blank=True)
    estate = models.ForeignKey(Estate, on_delete=models.PROTECT, null=True, blank=True, related_name="complaints")
    raised_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="complaints")
    category = models.CharField(max_length=80)
    location = models.CharField(max_length=200)
    description = models.TextField()
    status = models.CharField(max_length=30, choices=Status.choices, default=Status.SUBMITTED)
    assigned_to = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="assigned_complaints")
    assigned_to_service = models.CharField(max_length=40, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]

    def save(self, *args, **kwargs):
        if not self.reference:
            self.reference = f"EV-{uuid.uuid4().hex[:12].upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.reference}: {self.category}"


class ComplaintUpdate(models.Model):
    complaint = models.ForeignKey(Complaint, on_delete=models.CASCADE, related_name="updates")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    message = models.TextField()
    status = models.CharField(max_length=30, choices=Status.choices, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class CommunityIssue(models.Model):
    """A shared operational issue. Never use it for personal complaints."""
    # Nullable only for community records created before the author field existed.
    # New posts always set this in raise_community_issue().
    raised_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="community_issues", null=True, blank=True)
    estate = models.ForeignKey(Estate, on_delete=models.PROTECT, null=True, blank=True, related_name="community_issues")
    show_author = models.BooleanField(default=False, help_text="Show the resident's name on the community board.")
    title = models.CharField(max_length=160)
    area = models.CharField(max_length=160)
    summary = models.TextField(help_text="No names, unit numbers, evidence, or private case details.")
    image = models.ImageField(upload_to="community_issues/", null=True, blank=True)
    status = models.CharField(max_length=30, choices=Status.choices, default=Status.SUBMITTED)
    published = models.BooleanField(default=False)
    share_count = models.PositiveIntegerField(default=0)
    assigned_to = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="assigned_community_issues")
    assigned_to_service = models.CharField(max_length=40, blank=True, default="")
    picked_at = models.DateTimeField(null=True, blank=True)
    closed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]
        indexes = [models.Index(fields=["estate", "published", "status", "-updated_at"])]

    def __str__(self):
        return self.title

    @property
    def reference(self):
        return f"CI-{self.pk:05d}"

    @property
    def likes_count(self):
        return self.reactions.filter(kind=CommunityReaction.Kind.LIKE).count()

    @property
    def approved_comments_count(self):
        return self.comments.filter(is_approved=True).count()

    @property
    def dislikes_count(self):
        return self.reactions.filter(kind=CommunityReaction.Kind.DISLIKE).count()

    @property
    def days_in_progress(self):
        if not self.picked_at:
            return None
        end = self.closed_at or timezone.now()
        return max(0, (end.date() - self.picked_at.date()).days)


class CommunityComment(models.Model):
    issue = models.ForeignKey(CommunityIssue, on_delete=models.CASCADE, related_name="comments")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    message = models.TextField()
    is_approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]


class CommunityIssueUpdate(models.Model):
    class ActivityType(models.TextChoices):
        STATUS = "status", "Status update"
        DETAILS = "details", "Issue details updated"

    issue = models.ForeignKey(CommunityIssue, on_delete=models.CASCADE, related_name="updates")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    message = models.TextField()
    status = models.CharField(max_length=30, choices=Status.choices)
    activity_type = models.CharField(max_length=12, choices=ActivityType.choices, default=ActivityType.STATUS)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class CommunityReaction(models.Model):
    class Kind(models.TextChoices):
        LIKE = "like", "Like"
        DISLIKE = "dislike", "Dislike"

    issue = models.ForeignKey(CommunityIssue, on_delete=models.CASCADE, related_name="reactions")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    kind = models.CharField(max_length=10, choices=Kind.choices)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["issue", "user"], name="one_reaction_per_user_issue")]


class CommunityReport(models.Model):
    issue = models.ForeignKey(CommunityIssue, on_delete=models.CASCADE, related_name="reports")
    reported_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["issue", "reported_by"], name="one_report_per_user_issue")]


class Notification(models.Model):
    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="estatevoice_notifications")
    estate = models.ForeignKey(Estate, on_delete=models.CASCADE, null=True, blank=True, related_name="notifications")
    title = models.CharField(max_length=180)
    message = models.CharField(max_length=300)
    link = models.CharField(max_length=300, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class ResidentConnection(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        ACCEPTED = "accepted", "Accepted"
        REJECTED = "rejected", "Rejected"

    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="sent_connection_requests")
    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="received_connection_requests")
    estate = models.ForeignKey(Estate, on_delete=models.CASCADE, null=True, blank=True, related_name="connections")
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["sender", "recipient"], name="one_connection_direction")]
        ordering = ["-updated_at"]


class DirectMessage(models.Model):
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="sent_direct_messages")
    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="received_direct_messages")
    estate = models.ForeignKey(Estate, on_delete=models.CASCADE, null=True, blank=True, related_name="direct_messages")
    body = models.TextField(max_length=2000)
    created_at = models.DateTimeField(auto_now_add=True)
    read_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["created_at"]
