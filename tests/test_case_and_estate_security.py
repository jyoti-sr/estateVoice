from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from complaints.models import Complaint, Estate, EstateMembership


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
        self.assertNotContains(response, self.other.username)

    def test_connection_request_to_other_estate_is_not_found(self):
        self.client.force_login(self.user)
        session = self.client.session
        session["active_estate_id"] = self.estate.pk
        session.save()
        response = self.client.post(reverse("send_connection_request", args=[self.other.pk]))
        self.assertEqual(response.status_code, 404)
