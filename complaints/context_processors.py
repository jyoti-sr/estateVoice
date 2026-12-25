import logging

from django.db.models import Q
from django.utils import timezone
from .models import DirectMessage, EstateMembership, ResidentConnection


logger = logging.getLogger(__name__)


def estatevoice_navigation(request):
    if not request.user.is_authenticated:
        return {"is_director_user": False, "is_dgm_user": False, "unread_notification_count": 0, "unread_message_count": 0, "message_contacts": []}
    membership = EstateMembership.objects.filter(user=request.user, estate_id=request.session.get("active_estate_id"), status=EstateMembership.Status.APPROVED).select_related("estate").first()
    if membership:
        # Never overwrite an estate role with Resident from the Director group.
        has_director_group = request.user.groups.filter(name__iexact="Director").exists()
        if has_director_group and membership.role != EstateMembership.Role.DIRECTOR:
            previous_role = membership.role
            membership.role = EstateMembership.Role.DIRECTOR
            membership.save(update_fields=["role", "updated_at"])
            logger.info(
                "event=director_role_synced user_id=%s estate_id=%s previous_role=%s source=navigation",
                request.user.pk,
                membership.estate_id,
                previous_role,
            )
    is_director = bool(membership and membership.role == EstateMembership.Role.DIRECTOR)
    is_dgm = False
    connections = ResidentConnection.objects.filter(
        Q(sender=request.user) | Q(recipient=request.user),
        estate_id=request.session.get("active_estate_id"),
        status=ResidentConnection.Status.ACCEPTED,
    ).select_related("sender", "recipient")
    message_contacts = [item.recipient if item.sender_id == request.user.id else item.sender for item in connections]
    for contact in message_contacts:
        unread_count = DirectMessage.objects.filter(
            sender=contact, recipient=request.user,
            estate_id=request.session.get("active_estate_id"), read_at__isnull=True,
        ).count()
        contact.message_unread_count = unread_count
        if unread_count:
            contact.username = f"{contact.username} ({unread_count})"
    active_partner = None
    active_messages = []
    if request.GET.get("close_messages") == "1":
        request.session.pop("active_message_partner_id", None)
    requested_partner_id = request.GET.get("message_partner")
    if requested_partner_id and requested_partner_id.isdigit():
        candidate_id = int(requested_partner_id)
        if any(contact.pk == candidate_id for contact in message_contacts):
            request.session["active_message_partner_id"] = candidate_id
    active_partner_id = int(requested_partner_id) if requested_partner_id and requested_partner_id.isdigit() else None
    if active_partner_id:
        active_partner = next((contact for contact in message_contacts if contact.pk == active_partner_id), None)
        if active_partner:
            DirectMessage.objects.filter(
                sender=active_partner, recipient=request.user,
                estate_id=request.session.get("active_estate_id"), read_at__isnull=True,
            ).update(read_at=timezone.now())
            active_partner.message_unread_count = 0
            active_partner.username = active_partner.username.split(" •")[0]
            active_messages = DirectMessage.objects.filter(
                Q(sender=request.user, recipient=active_partner) | Q(sender=active_partner, recipient=request.user),
                estate_id=request.session.get("active_estate_id"),
            ).select_related("sender")
    return {
        "is_director_user": is_director,
        "is_dgm_user": is_dgm,
        "active_estate_name": membership.estate.name if membership else None,
        "unread_notification_count": request.user.estatevoice_notifications.filter(is_read=False).exclude(title="New direct message").count(),
        "unread_message_count": DirectMessage.objects.filter(
            recipient=request.user, estate_id=request.session.get("active_estate_id"), read_at__isnull=True,
        ).exists(),
        "message_contacts": message_contacts,
        "global_active_message_partner": active_partner,
        "global_active_messages": active_messages,
        "open_message_drawer": bool(active_partner),
    }
