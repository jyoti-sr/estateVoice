from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

from complaints.models import Complaint, Estate, EstateMembership


@override_settings(STORAGES={
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
})
class CaseAndEstateSecurityTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user("resident", password="safe-password-123")
        self.other = get_user_model().objects.create_user("other", password="safe-password-123")
        self.estate = Estate.objects.create(name="Estate A")
        self.other_estate = Estate.objects.create(name="Estate B")
        EstateMembership.objects.create(user=self.user, estate=self.estate, status="approved")
        EstateMembership.objects.create(user=self.other, estate=self.other_estate, status="approved")

    def test_complaint_references_are_unique(self):
        first = Complaint.objects.create(raised_by=self.user, estate=self.estate, category="Noise", location="Block A", description="Test")
        second = Complaint.objects.create(raised_by=self.user, estate=self.estate, category="Noise", location="Block B", description="Test")
        self.assertNotEqual(first.reference, second.reference)

    def test_directory_hides_residents_of_other_estates(self):
        self.client.force_login(self.user)
        session = self.client.session
        session["active_estate_id"] = self.estate.pk
        session.save()
        response = self.client.get(reverse("resident_directory"), {"q": self.other.username})
        self.assertEqual(list(response.context["resident_rows"]), [])

    def test_directory_searches_first_name_last_name_and_username(self):
        colleague = get_user_model().objects.create_user(
            "estate-neighbour",
            first_name="Ada",
            last_name="Lovelace",
            password="safe-password-123",
        )
        EstateMembership.objects.create(user=colleague, estate=self.estate, status="approved")
        self.client.force_login(self.user)
        session = self.client.session
        session["active_estate_id"] = self.estate.pk
        session.save()
        for search_term in ("Ada", "Lovelace", "estate-neighbour"):
            response = self.client.get(reverse("resident_directory"), {"q": search_term})
            self.assertContains(response, colleague.username)

    def test_connection_request_to_other_estate_is_not_found(self):
        self.client.force_login(self.user)
        session = self.client.session
        session["active_estate_id"] = self.estate.pk
        session.save()
        response = self.client.post(reverse("send_connection_request", args=[self.other.pk]))
        self.assertEqual(response.status_code, 404)

    def test_director_can_open_personal_case_pages(self):
        director = get_user_model().objects.create_user("director", password="safe-password-123")
        EstateMembership.objects.create(
            user=director,
            estate=self.estate,
            role=EstateMembership.Role.DIRECTOR,
            status=EstateMembership.Status.APPROVED,
        )
        self.client.force_login(director)
        session = self.client.session
        session["active_estate_id"] = self.estate.pk
        session.save()

        for name in ("dashboard", "raise_complaint", "raise_community_issue"):
            response = self.client.get(reverse(name))
            self.assertEqual(response.status_code, 200)
