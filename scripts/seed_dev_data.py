"""Development-only seed data.

Run from the project root with:
    python manage.py shell < scripts/seed_dev_data.py
"""

from django.contrib.auth import get_user_model
from django.db import transaction

from complaints.models import CommunityIssue, Complaint, Estate, EstateMembership, ResidentProfile


User = get_user_model()
PASSWORD = "DevTest123!"


def get_test_user(username, email, first_name, role, house_number):
    account, created = User.objects.get_or_create(
        username=username,
        defaults={
            "email": email,
            "first_name": first_name,
            "last_name": "Test",
            "is_active": True,
        },
    )
    if created:
        account.set_password(PASSWORD)
        account.save(update_fields=["password"])

    ResidentProfile.objects.get_or_create(
        user=account,
        defaults={
            "requested_role": role,
            "house_lane": "parklands_park",
            "house_number": house_number,
        },
    )
    EstateMembership.objects.update_or_create(
        user=account,
        estate=estate,
        defaults={
            "role": role,
            "status": EstateMembership.Status.APPROVED,
        },
    )
    return account


with transaction.atomic():
    estate, _ = Estate.objects.get_or_create(
        name="Development Estate",
        defaults={"description": "Development test estate"},
    )

    resident = get_test_user(
        "devresident",
        "devresident@example.com",
        "Resident",
        EstateMembership.Role.RESIDENT,
        "1",
    )
    get_test_user(
        "devdirector",
        "devdirector@example.com",
        "Director",
        EstateMembership.Role.DIRECTOR,
        "2",
    )
    get_test_user(
        "devmanagement",
        "devmanagement@example.com",
        "Management",
        EstateMembership.Role.MANAGEMENT,
        "3",
    )

    for number in range(1, 21):
        Complaint.objects.get_or_create(
            raised_by=resident,
            estate=estate,
            category=f"Private test issue {number}",
            location=f"Block {number}",
            defaults={
                "description": f"Development private complaint number {number}.",
            },
        )
        CommunityIssue.objects.get_or_create(
            raised_by=resident,
            estate=estate,
            title=f"Community test issue {number}",
            defaults={
                "area": "Shared estate area",
                "summary": f"Development community issue number {number}.",
                "published": True,
                "show_author": False,
            },
        )

print("Development seed data created.")
print("Users: devresident, devdirector, devmanagement")
print("Password:", PASSWORD)
print("Private complaints: 20")
print("Community issues: 20")
