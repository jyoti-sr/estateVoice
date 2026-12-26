"""Regression coverage for EstateVoice's core user-facing workflows.

These tests intentionally exercise URLs and permissions so a future change cannot
silently break a resident or Director journey.
"""

from datetime import timedelta

from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import make_password
from django.core import mail
from django.db import IntegrityError, transaction
from django.test import TestCase, override_settings
from django.conf import settings
from django.urls import reverse
from django.utils import timezone

from complaints.forms import ResidentRegistrationForm
from complaints.models import (
    Complaint,
    CommunityComment,
    CommunityIssue,
    DirectMessage,
    Estate,
    EstateMembership,
    Notification,
    PasswordResetOTP,
    RegistrationEmailVerification,
    ResidentConnection,
    ResidentProfile,
)


User = get_user_model()
TEST_STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
}


@override_settings(STORAGES=TEST_STORAGES)
class EstateVoiceTestCase(TestCase):
    def setUp(self):
        self.estate = Estate.objects.create(name="Parklands")
        self.other_estate = Estate.objects.create(name="Other estate")
        self.resident = self.make_user("resident", "resident@example.com")
        self.director = self.make_user("director", "director@example.com")
        self.other = self.make_user("other", "other@example.com")
        self.membership(self.resident, EstateMembership.Role.RESIDENT)
        self.membership(self.director, EstateMembership.Role.DIRECTOR)
        EstateMembership.objects.create(
            user=self.other,
            estate=self.other_estate,
            role=EstateMembership.Role.RESIDENT,
            status=EstateMembership.Status.APPROVED,
        )

    def make_user(self, username, email):
        return User.objects.create_user(username=username, email=email, password="Safe-password-123")

    def membership(self, user, role):
        return EstateMembership.objects.create(
            user=user,
            estate=self.estate,
            role=role,
            status=EstateMembership.Status.APPROVED,
        )

    def activate_estate(self, user):
        self.client.force_login(user)
        session = self.client.session
        session["active_estate_id"] = self.estate.pk
        session.save()


class RegistrationAndAuthenticationRegressionTests(EstateVoiceTestCase):
    def test_username_availability_is_case_insensitive(self):
        taken = self.client.get(reverse("username_availability"), {"username": "RESIDENT"})
        available = self.client.get(reverse("username_availability"), {"username": "new-username"})

        self.assertJSONEqual(taken.content, {"available": False, "message": "That username is already in use. Try another one."})
        self.assertJSONEqual(available.content, {"available": True, "message": "Username is available."})

    def test_user_model_normalizes_username_to_lowercase(self):
        account = User.objects.create_user("MixedCaseUser", password="Safe-password-123")
        account.refresh_from_db()
        self.assertEqual(account.username, "mixedcaseuser")

    def test_house_number_must_belong_to_selected_house_lane(self):
        data = {
            "first_name": "Address",
            "last_name": "Tester",
            "email": "address@example.com",
            "requested_role": EstateMembership.Role.RESIDENT,
            "house_lane": "parklands_parade",
            "house_number": "50",
            "username": "address-tester",
            "password1": "Safe-password-123",
            "password2": "Safe-password-123",
            "consent": "on",
        }
        self.assertTrue(ResidentRegistrationForm(data=data).is_valid())
        data["house_number"] = "51"
        invalid_form = ResidentRegistrationForm(data=data)
        self.assertFalse(invalid_form.is_valid())
        self.assertIn("house_number", invalid_form.errors)

    def test_only_one_account_can_use_a_house_address(self):
        ResidentProfile.objects.create(
            user=self.resident,
            house_lane="parklands_parade",
            house_number="50",
        )
        form = ResidentRegistrationForm(data={
            "first_name": "Second",
            "last_name": "Person",
            "email": "second@example.com",
            "requested_role": EstateMembership.Role.RESIDENT,
            "house_lane": "parklands_parade",
            "house_number": "50",
            "username": "second-person",
            "password1": "Safe-password-123",
            "password2": "Safe-password-123",
            "consent": "on",
        })
        self.assertFalse(form.is_valid())
        self.assertIn("already registered", form.errors["house_number"][0])

        with self.assertRaises(IntegrityError), transaction.atomic():
            ResidentProfile.objects.create(
                user=self.director,
                house_lane="parklands_parade",
                house_number="50",
            )

    def test_registration_is_blocked_until_email_is_verified(self):
        response = self.client.get(reverse("register"))
        self.assertRedirects(response, reverse("registration_email_request"))

    def test_verified_email_can_create_one_normalized_account(self):
        email = "new.user@example.com"
        RegistrationEmailVerification.objects.create(
            email=email,
            code_hash=make_password("123456"),
            expires_at=timezone.now() + timedelta(minutes=10),
            verified_at=timezone.now(),
        )
        session = self.client.session
        session["registration_verified_email"] = email
        session.save()

        response = self.client.post(reverse("register"), {
            "first_name": "New",
            "last_name": "User",
            "email": email.upper(),
            "requested_role": EstateMembership.Role.RESIDENT,
            "house_lane": "parklands_park",
            "house_number": 13,
            "username": "New.User",
            "password1": "Safe-password-123",
            "password2": "Safe-password-123",
            "consent": "on",
        })

        self.assertRedirects(response, reverse("estate_home"))
        account = User.objects.get(email=email)
        self.assertEqual(account.username, "new.user")
        self.assertEqual(account.resident_profile.requested_role, EstateMembership.Role.RESIDENT)
        self.assertFalse(RegistrationEmailVerification.objects.filter(email=email).exists())

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_password_reset_request_generates_email_and_otp(self):
        response = self.client.post(reverse("password_reset_request"), {"email": "RESIDENT@EXAMPLE.COM"})

        self.assertRedirects(response, reverse("password_reset_verify"))
        self.assertEqual(len(mail.outbox), 1)
        self.assertTrue(PasswordResetOTP.objects.filter(user=self.resident).exists())

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_password_reset_request_is_rate_limited(self):
        for _ in range(3):
            self.client.post(reverse("password_reset_request"), {"email": self.resident.email})
        response = self.client.post(reverse("password_reset_request"), {"email": self.resident.email})

        self.assertRedirects(response, reverse("password_reset_request"))
        self.assertEqual(len(mail.outbox), 3)

    def test_password_reset_unknown_email_does_not_open_an_otp_error_page(self):
        response = self.client.post(reverse("password_reset_request"), {"email": "unknown@example.com"})

        self.assertRedirects(response, reverse("password_reset_request"))
        self.assertContains(response, "If that email address has an account, we have sent a verification code.")

    def test_registration_code_request_is_rate_limited(self):
        for _ in range(3):
            self.client.post(reverse("registration_email_request"), {"email": "new@example.com"})
        response = self.client.post(reverse("registration_email_request"), {"email": "new@example.com"})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Too many verification-code requests")

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_expired_unfinished_registration_can_request_a_new_code_with_same_email(self):
        email = "unfinished@example.com"
        RegistrationEmailVerification.objects.create(
            email=email,
            code_hash=make_password("123456"),
            expires_at=timezone.now() - timedelta(minutes=1),
            verified_at=timezone.now() - timedelta(minutes=20),
        )

        response = self.client.post(reverse("registration_email_request"), {"email": email})

        self.assertRedirects(response, reverse("registration_email_verify"))
        verification = RegistrationEmailVerification.objects.get(email=email)
        self.assertIsNone(verification.verified_at)
        self.assertGreater(verification.expires_at, timezone.now())
        self.assertFalse(User.objects.filter(email__iexact=email).exists())
        self.assertEqual(len(mail.outbox), 1)

    def test_registration_otp_stops_after_five_invalid_attempts(self):
        RegistrationEmailVerification.objects.create(
            email="verify@example.com",
            code_hash=make_password("123456"),
            expires_at=timezone.now() + timedelta(minutes=10),
        )
        session = self.client.session
        session["registration_email_pending"] = "verify@example.com"
        session.save()
        for _ in range(5):
            self.client.post(reverse("registration_email_verify"), {"code": "000000"})
        verification = RegistrationEmailVerification.objects.get(email="verify@example.com")
        self.assertEqual(verification.attempts, 5)

    def test_standard_password_validators_are_enabled(self):
        self.assertGreaterEqual(len(settings.AUTH_PASSWORD_VALIDATORS), 4)

    def test_https_security_settings_are_configured(self):
        self.assertEqual(settings.SECURE_PROXY_SSL_HEADER, ("HTTP_X_FORWARDED_PROTO", "https"))
        self.assertEqual(settings.SECURE_REFERRER_POLICY, "strict-origin-when-cross-origin")


class MessagingAndSharingNegativeRegressionTests(EstateVoiceTestCase):
    def activate(self, user):
        self.client.force_login(user)
        session = self.client.session
        session["active_estate_id"] = self.estate.pk
        session.save()

    def test_share_from_another_estate_is_not_allowed(self):
        issue = CommunityIssue.objects.create(
            estate=self.other_estate, raised_by=self.other, title="Private estate issue",
            area="Block A", summary="Not visible here", published=True,
        )
        self.activate(self.resident)
        response = self.client.post(reverse("share_community_issue", args=[issue.pk]), HTTP_X_REQUESTED_WITH="XMLHttpRequest")
        self.assertEqual(response.status_code, 404)
        issue.refresh_from_db()
        self.assertEqual(issue.share_count, 0)

    def test_unconnected_user_cannot_open_or_send_private_message(self):
        self.activate(self.resident)
        response = self.client.get(reverse("direct_message_thread", args=[self.director.pk]))
        self.assertEqual(response.status_code, 404)
        response = self.client.post(reverse("direct_message_thread", args=[self.director.pk]), {"body": "Should not send"})
        self.assertEqual(response.status_code, 404)

    def test_share_ajax_returns_count_without_comment_markup(self):
        issue = CommunityIssue.objects.create(
            estate=self.estate, raised_by=self.resident, title="Shared issue",
            area="Block A", summary="A summary", published=True,
        )
        self.activate(self.resident)
        response = self.client.post(reverse("share_community_issue", args=[issue.pk]), HTTP_X_REQUESTED_WITH="XMLHttpRequest")
        self.assertEqual(response.status_code, 200)
        self.assertJSONEqual(response.content, {"share_count": 1})

    def accepted_connection(self):
        return ResidentConnection.objects.create(
            sender=self.resident, recipient=self.director, estate=self.estate,
            status=ResidentConnection.Status.ACCEPTED,
        )

    def test_private_message_notifies_only_selected_recipient(self):
        self.accepted_connection()
        self.activate(self.resident)
        response = self.client.post(
            reverse("direct_message_thread", args=[self.director.pk]),
            {"body": "Hello director"}, HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(response.status_code, 200)
        notification = Notification.objects.get(title__startswith="New message from")
        self.assertEqual(notification.recipient_id, self.director.pk)
        self.assertFalse(Notification.objects.filter(recipient=self.other, title__startswith="New message from").exists())

    def test_unread_count_is_per_sender_and_clears_when_chat_opens(self):
        self.accepted_connection()
        DirectMessage.objects.create(sender=self.director, recipient=self.resident, estate=self.estate, body="Unread")
        self.activate(self.resident)
        response = self.client.get(reverse("estate_home"))
        contact = next(c for c in response.context["message_contacts"] if c.pk == self.director.pk)
        self.assertEqual(contact.message_unread_count, 1)
        self.client.get(reverse("direct_message_thread", args=[self.director.pk]))
        self.assertFalse(DirectMessage.objects.filter(sender=self.director, recipient=self.resident, read_at__isnull=True).exists())

    def test_non_admin_cannot_create_estate(self):
        self.activate(self.resident)
        response = self.client.get(reverse("create_estate"))
        self.assertEqual(response.status_code, 403)

    def test_admin_can_create_estate(self):
        self.resident.is_staff = True
        self.resident.save(update_fields=["is_staff"])
        self.activate(self.resident)
        response = self.client.post(reverse("create_estate"), {"name": "Admin Estate"})
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Estate.objects.filter(name="Admin Estate").exists())

    def test_director_dashboard_shows_actual_reporter(self):
        issue = CommunityIssue.objects.create(
            estate=self.estate, raised_by=self.resident, title="Parking obstruction",
            area="Block C", summary="Reported post", published=True,
        )
        CommunityReport.objects.create(issue=issue, reported_by=self.other)
        self.activate(self.director)
        response = self.client.get(reverse("staff_dashboard"))
        self.assertEqual(response.status_code, 200)
        reported_issue = response.context["reported_issues"].get(pk=issue.pk)
        self.assertEqual(list(reported_issue.reports.values_list("reported_by__username", flat=True)), [self.other.username])
        self.assertNotEqual(self.other.username, issue.raised_by.username)

    def test_community_feed_prioritizes_latest_comment_activity(self):
        older_issue = CommunityIssue.objects.create(
            estate=self.estate, raised_by=self.resident, title="Older issue",
            area="Block A", summary="Older", published=True,
        )
        newer_issue = CommunityIssue.objects.create(
            estate=self.estate, raised_by=self.resident, title="Newer issue",
            area="Block B", summary="Newer", published=True,
        )
        CommunityComment.objects.create(issue=older_issue, author=self.resident, message="Recent update", is_approved=True)
        self.activate(self.resident)
        response = self.client.get(reverse("community_issues"))
        self.assertEqual(response.context["page_obj"][0].pk, older_issue.pk)
        self.assertNotEqual(response.context["page_obj"][0].pk, newer_issue.pk)

    def test_owner_cannot_edit_or_delete_private_case_after_status_change(self):
        case = Complaint.objects.create(
            estate=self.estate, raised_by=self.resident, category="Noise",
            location="Block A", description="Private case", status="in_progress",
        )
        self.activate(self.resident)
        self.assertEqual(self.client.get(reverse("edit_complaint", args=[case.pk])).status_code, 403)
        self.assertEqual(self.client.post(reverse("delete_complaint", args=[case.pk])).status_code, 403)
        self.assertTrue(Complaint.objects.filter(pk=case.pk).exists())

    def test_owner_cannot_edit_or_delete_picked_community_issue(self):
        issue = CommunityIssue.objects.create(
            estate=self.estate, raised_by=self.resident, title="Picked issue",
            area="Block A", summary="Community case", published=True,
            status="in_progress", picked_at=timezone.now(),
        )
        self.activate(self.resident)
        self.assertEqual(self.client.get(reverse("edit_community_issue", args=[issue.pk])).status_code, 403)
        self.assertEqual(self.client.post(reverse("delete_community_issue", args=[issue.pk])).status_code, 403)
        self.assertTrue(CommunityIssue.objects.filter(pk=issue.pk).exists())

    def test_changing_private_case_status_preserves_existing_assignee(self):
        case = Complaint.objects.create(
            estate=self.estate, raised_by=self.resident, category="Noise",
            location="Block A", description="Assigned case", status="submitted",
            assigned_to=self.director,
        )
        self.activate(self.director)
        response = self.client.post(reverse("staff_case_detail", args=[case.pk]), {
            "status": "in_progress", "message": "Starting work",
            "assigned_to": str(self.director.pk), "assigned_to_service": "",
        })
        self.assertEqual(response.status_code, 302)
        case.refresh_from_db()
        self.assertEqual(case.assigned_to_id, self.director.pk)

    def test_private_status_assignment_change_is_logged_and_notifies_owner(self):
        case = Complaint.objects.create(
            estate=self.estate, raised_by=self.resident, category="Noise",
            location="Block A", description="Assignment log", status="submitted",
        )
        self.activate(self.director)
        response = self.client.post(reverse("staff_case_detail", args=[case.pk]), {
            "status": "resolved", "assigned_to": str(self.director.pk),
            "assigned_to_service": "", "message": "Resolved by Director",
        })
        self.assertEqual(response.status_code, 302)
        case.refresh_from_db()
        self.assertEqual(case.assigned_to_id, self.director.pk)
        update = case.updates.latest("created_at")
        self.assertIn("status changed to Resolved", update.message)
        self.assertIn("assigned to director", update.message.lower())
        self.assertTrue(Notification.objects.filter(recipient=self.resident, title="Director updated your issue").exists())

    def test_private_status_change_preserves_service_assignment(self):
        case = Complaint.objects.create(
            estate=self.estate, raised_by=self.resident, category="Parking",
            location="Block A", description="Service assignment", status="submitted",
            assigned_to_service="APCOA Ireland",
        )
        self.activate(self.director)
        response = self.client.post(reverse("staff_case_detail", args=[case.pk]), {
            "status": "resolved", "assigned_to": "", "assigned_to_service": "", "message": "Resolved",
        })
        self.assertEqual(response.status_code, 302)
        case.refresh_from_db()
        self.assertEqual(case.assigned_to_service, "APCOA Ireland")
        self.assertIsNone(case.assigned_to_id)

    def test_community_status_change_preserves_service_assignment(self):
        issue = CommunityIssue.objects.create(
            estate=self.estate, raised_by=self.resident, title="Service issue",
            area="Block A", summary="Service assignment", published=True,
            status="submitted", assigned_to_service="Landscaper",
        )
        self.activate(self.director)
        response = self.client.post(reverse("staff_community_issue_detail", args=[issue.pk]), {
            "status": "resolved", "assigned_to": "", "assigned_to_service": "", "message": "Resolved",
        })
        self.assertEqual(response.status_code, 302)
        issue.refresh_from_db()
        self.assertEqual(issue.assigned_to_service, "Landscaper")
        self.assertIsNone(issue.assigned_to_id)

    def test_message_drawer_does_not_auto_open_on_other_pages(self):
        self.accepted_connection()
        self.activate(self.resident)
        session = self.client.session
        session["active_message_partner_id"] = self.director.pk
        session.save()
        response = self.client.get(reverse("estate_home"))
        self.assertFalse(response.context["open_message_drawer"])
        self.assertIsNone(response.context["global_active_message_partner"])
        self.assertEqual(settings.SECURE_HSTS_SECONDS, 0)  # HTTP test client/local development

    def test_login_accepts_username_regardless_of_case(self):
        response = self.client.post(reverse("login"), {
            "username": "RESIDENT",
            "password": "Safe-password-123",
        })
        self.assertRedirects(response, reverse("estate_home"))

    def test_failed_logins_are_rate_limited(self):
        for _ in range(5):
            self.client.post(reverse("login"), {"username": self.resident.username, "password": "wrong-password"})
        response = self.client.post(reverse("login"), {"username": self.resident.username, "password": "wrong-password"})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Too many unsuccessful login attempts")


class CommunityAndCaseRegressionTests(EstateVoiceTestCase):
    def test_community_user_content_is_html_escaped(self):
        issue = CommunityIssue.objects.create(
            estate=self.estate,
            raised_by=self.resident,
            title="<script>alert('issue')</script>",
            area="Garden",
            summary="<img src=x onerror=alert('summary')>",
            published=True,
        )
        CommunityComment.objects.create(
            issue=issue,
            author=self.resident,
            message="<script>alert('comment')</script>",
            is_approved=True,
        )
        self.activate_estate(self.resident)

        response = self.client.get(reverse("community_issues"))
        content = response.content.decode()
        self.assertNotIn("<script>alert('issue')</script>", content)
        self.assertNotIn("<script>alert('comment')</script>", content)
        self.assertIn("&lt;script&gt;alert(&#x27;issue&#x27;)&lt;/script&gt;", content)
        self.assertIn("&lt;script&gt;alert(&#x27;comment&#x27;)&lt;/script&gt;", content)

    def test_community_comments_are_rate_limited(self):
        issue = CommunityIssue.objects.create(
            estate=self.estate,
            raised_by=self.resident,
            title="Comment limit",
            area="Garden",
            summary="Test issue.",
            published=True,
        )
        self.activate_estate(self.resident)
        for index in range(10):
            self.client.post(reverse("add_community_comment", args=[issue.pk]), {"message": f"Comment {index}"})
        response = self.client.post(reverse("add_community_comment", args=[issue.pk]), {"message": "Blocked comment"})

        self.assertRedirects(response, reverse("community_issues"))
        self.assertEqual(issue.comments.count(), 10)

    def test_resident_can_raise_community_issue_and_director_is_notified(self):
        self.activate_estate(self.resident)
        response = self.client.post(reverse("raise_community_issue"), {
            "title": "Broken gate",
            "area": "North entrance",
            "summary": "The shared gate does not close.",
        })

        self.assertRedirects(response, reverse("community_issues"))
        issue = CommunityIssue.objects.get(title="Broken gate")
        self.assertFalse(issue.show_author)
        self.assertTrue(Notification.objects.filter(recipient=self.director, title="New community issue").exists())

    def test_resident_private_case_notifies_director_without_private_description(self):
        self.activate_estate(self.resident)
        response = self.client.post(reverse("raise_complaint"), {
            "category": "Noise",
            "location": "Private apartment",
            "description": "Private information that must not appear in the notification.",
        })

        complaint = Complaint.objects.get(raised_by=self.resident)
        self.assertRedirects(response, reverse("complaint_detail", args=[complaint.pk]))
        notification = Notification.objects.get(recipient=self.director, title="New private case")
        self.assertIn(complaint.reference, notification.message)
        self.assertNotIn(complaint.description, notification.message)
        self.assertEqual(notification.link, reverse("staff_case_detail", args=[complaint.pk]))

    def test_anonymous_community_issue_hides_reporter_from_residents(self):
        issue = CommunityIssue.objects.create(
            estate=self.estate,
            raised_by=self.resident,
            title="Anonymous issue",
            area="Car park",
            summary="A shared problem.",
            published=True,
            show_author=False,
        )
        viewer = self.make_user("viewer", "viewer@example.com")
        self.membership(viewer, EstateMembership.Role.RESIDENT)
        self.activate_estate(viewer)
        response = self.client.get(reverse("community_issues"))

        self.assertContains(response, "Estate resident")
        self.assertNotContains(response, "Reported by:")
        self.assertNotContains(response, f"<strong>{self.resident.username}</strong>", html=True)
        self.assertEqual(issue.reference, f"CI-{issue.pk:05d}")

    def test_director_can_raise_personal_community_and_private_cases(self):
        self.activate_estate(self.director)
        for name in ("dashboard", "raise_complaint", "raise_community_issue"):
            self.assertEqual(self.client.get(reverse(name)).status_code, 200)

        response = self.client.post(reverse("raise_complaint"), {
            "category": "Lighting",
            "location": "Unit 3",
            "description": "The private hallway light is out.",
        })
        complaint = Complaint.objects.get(raised_by=self.director)
        self.assertRedirects(response, reverse("complaint_detail", args=[complaint.pk]))
        self.assertTrue(complaint.reference.startswith("EV-"))

    def test_director_case_update_requires_message_and_notifies_resident(self):
        complaint = Complaint.objects.create(
            estate=self.estate,
            raised_by=self.resident,
            category="Noise",
            location="Block A",
            description="Persistent noise.",
        )
        self.activate_estate(self.director)
        url = reverse("staff_case_detail", args=[complaint.pk])

        invalid = self.client.post(url, {"status": "in_progress", "assigned_to": "", "message": ""})
        self.assertEqual(invalid.status_code, 200)
        complaint.refresh_from_db()
        self.assertEqual(complaint.status, "submitted")

        response = self.client.post(url, {"status": "in_progress", "assigned_to": "", "message": "Work has started."})
        self.assertRedirects(response, url)
        complaint.refresh_from_db()
        self.assertEqual(complaint.status, "in_progress")
        self.assertTrue(Notification.objects.filter(recipient=self.resident, title="Your private case was updated").exists())

    def test_only_comment_owner_can_edit_or_delete_comment(self):
        issue = CommunityIssue.objects.create(
            estate=self.estate,
            raised_by=self.resident,
            title="Issue",
            area="Garden",
            summary="Summary",
            published=True,
        )
        comment = CommunityComment.objects.create(issue=issue, author=self.resident, message="Original", is_approved=True)
        self.activate_estate(self.director)

        self.assertEqual(self.client.post(reverse("edit_community_comment", args=[comment.pk]), {"message": "Changed"}).status_code, 404)
        self.assertEqual(self.client.post(reverse("delete_community_comment", args=[comment.pk])).status_code, 404)
        comment.refresh_from_db()
        self.assertEqual(comment.message, "Original")

    def test_director_community_update_notifies_the_issue_reporter(self):
        issue = CommunityIssue.objects.create(
            estate=self.estate,
            raised_by=self.resident,
            title="Damaged pavement",
            area="Main road",
            summary="A paving slab is loose.",
            published=True,
        )
        self.activate_estate(self.director)
        response = self.client.post(reverse("staff_community_issue_detail", args=[issue.pk]), {
            "status": "in_progress",
            "message": "Contractor has been asked to inspect it.",
        })

        self.assertRedirects(response, reverse("staff_community_issue_detail", args=[issue.pk]))
        issue.refresh_from_db()
        self.assertEqual(issue.status, "in_progress")
        self.assertTrue(Notification.objects.filter(recipient=self.resident, title="Director updated your issue").exists())

    def test_owner_edit_is_recorded_in_the_community_issue_timeline(self):
        issue = CommunityIssue.objects.create(
            estate=self.estate,
            raised_by=self.resident,
            title="Old title",
            area="Garden",
            summary="Original description.",
            published=True,
            show_author=True,
        )
        self.activate_estate(self.resident)
        response = self.client.post(reverse("edit_community_issue", args=[issue.pk]), {
            "title": "Updated title",
            "area": "Garden",
            "summary": "Updated description.",
            "show_author": "on",
        })

        self.assertRedirects(response, reverse("community_issues"))
        update = issue.updates.get()
        self.assertEqual(update.activity_type, "details")
        self.assertEqual(update.author, self.resident)
        self.assertIn('User updated Title from “Old title” to “Updated title”.', update.message)
        self.assertIn('User updated Description from “Original description.” to “Updated description.”', update.message)
        timeline = self.client.get(reverse("track_community_issue", args=[issue.pk]))
        self.assertContains(timeline, "Issue details updated")
        self.assertContains(timeline, self.resident.username)

    def test_profile_is_read_only(self):
        self.activate_estate(self.resident)
        self.assertEqual(self.client.get(reverse("profile")).status_code, 200)
        self.assertEqual(self.client.post(reverse("profile"), {"username": "changed"}).status_code, 405)


class EstateAndMessagingRegressionTests(EstateVoiceTestCase):
    def test_director_cannot_view_or_update_community_issue_from_another_estate(self):
        foreign_issue = CommunityIssue.objects.create(
            estate=self.other_estate,
            raised_by=self.other,
            title="Other estate issue",
            area="Other estate",
            summary="Must remain private to its estate.",
            published=True,
        )
        self.activate_estate(self.director)
        url = reverse("staff_community_issue_detail", args=[foreign_issue.pk])

        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.client.post(url, {
            "status": "closed",
            "message": "Attempted cross-estate update.",
        }).status_code, 404)
        foreign_issue.refresh_from_db()
        self.assertEqual(foreign_issue.status, "submitted")
        self.assertFalse(Notification.objects.filter(recipient=self.other, title="Director updated your issue").exists())

    def test_resident_cannot_open_director_dashboard_or_join_requests(self):
        self.activate_estate(self.resident)
        self.assertEqual(self.client.get(reverse("staff_dashboard")).status_code, 403)
        self.assertEqual(self.client.get(reverse("estate_join_requests")).status_code, 403)

    def test_director_can_approve_resident_and_director_join_request(self):
        applicant = self.make_user("applicant", "applicant@example.com")
        resident_request = EstateMembership.objects.create(user=applicant, estate=self.estate)
        director_requester = self.make_user("director-request", "director-request@example.com")
        director_request = EstateMembership.objects.create(
            user=director_requester,
            estate=self.estate,
            role=EstateMembership.Role.DIRECTOR,
        )
        self.activate_estate(self.director)

        approved = self.client.post(reverse("respond_estate_join_request", args=[resident_request.pk, "approve"]))
        self.assertRedirects(approved, reverse("estate_join_requests"))
        resident_request.refresh_from_db()
        self.assertEqual(resident_request.status, EstateMembership.Status.APPROVED)

        approved_director = self.client.post(reverse("respond_estate_join_request", args=[director_request.pk, "approve"]))
        self.assertRedirects(approved_director, reverse("estate_join_requests"))
        director_request.refresh_from_db()
        self.assertEqual(director_request.status, EstateMembership.Status.APPROVED)
        self.assertTrue(Notification.objects.filter(
            title="Estate join request approved",
            message__contains=self.director.username,
        ).exists())

    def test_messages_require_an_accepted_connection_in_active_estate(self):
        self.activate_estate(self.resident)
        self.assertEqual(self.client.get(reverse("direct_message_thread", args=[self.other.pk])).status_code, 404)

        colleague = self.make_user("colleague", "colleague@example.com")
        self.membership(colleague, EstateMembership.Role.RESIDENT)
        connection = ResidentConnection.objects.create(
            sender=self.resident,
            recipient=colleague,
            estate=self.estate,
            status=ResidentConnection.Status.ACCEPTED,
        )
        response = self.client.post(reverse("direct_message_thread", args=[colleague.pk]), {"body": "Hello"})

        self.assertRedirects(response, reverse("direct_message_thread", args=[colleague.pk]))
        self.assertTrue(DirectMessage.objects.filter(sender=self.resident, recipient=colleague, estate=self.estate, body="Hello").exists())
        self.assertEqual(connection.status, ResidentConnection.Status.ACCEPTED)

    def test_community_search_is_scoped_to_active_estate(self):
        CommunityIssue.objects.create(
            estate=self.other_estate,
            raised_by=self.other,
            title="Secret other-estate issue",
            area="Other",
            summary="Not visible here.",
            published=True,
        )
        self.activate_estate(self.resident)
        response = self.client.get(reverse("community_issues"), {"q": "Secret"})

        self.assertNotContains(response, "Secret other-estate issue")

    def test_community_search_with_ci_prefix_lists_all_estate_issues(self):
        CommunityIssue.objects.create(
            estate=self.estate,
            raised_by=self.resident,
            title="First CI issue",
            area="Road",
            summary="First issue.",
            published=True,
        )
        CommunityIssue.objects.create(
            estate=self.estate,
            raised_by=self.resident,
            title="Second CI issue",
            area="Garden",
            summary="Second issue.",
            published=True,
        )
        self.activate_estate(self.resident)
        response = self.client.get(reverse("community_issues"), {"q": "CI"})

        self.assertContains(response, "First CI issue")
        self.assertContains(response, "Second CI issue")

    def test_opening_notification_bell_marks_normal_notifications_read(self):
        notification = Notification.objects.create(
            recipient=self.resident,
            estate=self.estate,
            title="Your private case was updated",
            message="A Director added an update.",
            link=reverse("dashboard"),
        )
        direct_message_notice = Notification.objects.create(
            recipient=self.resident,
            estate=self.estate,
            title="New direct message",
            message="You have a message.",
        )
        self.activate_estate(self.resident)

        response = self.client.get(reverse("user_notifications"))
        self.assertEqual(response.status_code, 200)
        notification.refresh_from_db()
        direct_message_notice.refresh_from_db()
        self.assertTrue(notification.is_read)
        self.assertFalse(direct_message_notice.is_read)
