from django.db.models import Q
from .models import DirectMessage, EstateMembership, ResidentConnection


def estatevoice_navigation(request):
    if not request.user.is_authenticated:
        return {"is_management_user": False, "is_dgm_user": False, "unread_notification_count": 0, "unread_message_count": 0, "message_contacts": []}
    membership = EstateMembership.objects.filter(user=request.user, estate_id=request.session.get("active_estate_id"), status=EstateMembership.Status.APPROVED).select_related("estate").first()
    if membership:
        # Never overwrite an estate role with Resident from the old group.
        legacy_management = request.user.groups.filter(name__iexact="Management").exists()
        if legacy_management and membership.role != EstateMembership.Role.MANAGEMENT:
            membership.role = EstateMembership.Role.MANAGEMENT
            membership.save(update_fields=["role", "updated_at"])
    is_management = bool(membership and membership.role == EstateMembership.Role.MANAGEMENT)
    is_dgm = False
    connections = ResidentConnection.objects.filter(
        Q(sender=request.user) | Q(recipient=request.user), status=ResidentConnection.Status.ACCEPTED
    ).select_related("sender", "recipient")
    message_contacts = [item.recipient if item.sender_id == request.user.id else item.sender for item in connections]
    active_partner = None
    active_messages = []
    active_partner_id = request.session.get("active_message_partner_id")
    if active_partner_id:
        active_partner = next((contact for contact in message_contacts if contact.pk == active_partner_id), None)
        if active_partner:
            active_messages = DirectMessage.objects.filter(
                Q(sender=request.user, recipient=active_partner) | Q(sender=active_partner, recipient=request.user)
            ).select_related("sender")
    return {
        "is_management_user": is_management,
        "is_dgm_user": is_dgm,
        "active_estate_name": membership.estate.name if membership else None,
        "unread_notification_count": request.user.estatevoice_notifications.filter(is_read=False).exclude(title="New direct message").count(),
        "unread_message_count": DirectMessage.objects.filter(recipient=request.user, read_at__isnull=True).count(),
        "message_contacts": message_contacts,
        "global_active_message_partner": active_partner,
        "global_active_messages": active_messages,
    }
