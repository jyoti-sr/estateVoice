import logging
import secrets
import hashlib
from datetime import timedelta

from django.contrib import messages
from django.contrib.auth import get_user_model, login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.contrib.auth.hashers import check_password, make_password
from django.contrib.auth.password_validation import validate_password
from django.core.mail import send_mail
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.db.models import Count, F, Max, Prefetch, Q, Value
from django.db.models.functions import Coalesce, Greatest
from django.core.exceptions import ValidationError
from django.http import Http404, HttpResponseForbidden, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.views.decorators.http import require_GET, require_POST
from .forms import CaseInsensitiveAuthenticationForm, CommentForm, ComplaintForm, CommunityIssueForm, DirectMessageForm, EstateForm, PasswordResetConfirmForm, PasswordResetOTPForm, PasswordResetRequestForm, RegistrationEmailRequestForm, ResidentRegistrationForm, StaffCaseUpdateForm, StaffCommunityIssueUpdateForm
from .models import Complaint, ComplaintUpdate, CommunityComment, CommunityIssue, CommunityIssueUpdate, CommunityReaction, CommunityReport, DirectMessage, Estate, EstateMembership, Notification, PasswordResetOTP, RegistrationEmailVerification, ResidentConnection, ResidentProfile, SecurityRateLimit, Status
from .estate_addresses import LANE_NUMBERS


logger = logging.getLogger(__name__)


def rate_limited(request, scope, identity, *, limit, window_minutes):
    """Return True once a database-backed IP or account/email limit is exceeded."""
    client_ip = request.META.get("REMOTE_ADDR", "unknown")
    now = timezone.now()
    identities = (f"ip:{client_ip}", f"identity:{identity.lower()}")
    for value in identities:
        key = hashlib.sha256(f"{scope}:{value}".encode()).hexdigest()
        with transaction.atomic():
            try:
                record = SecurityRateLimit.objects.select_for_update().get(key=key)
            except SecurityRateLimit.DoesNotExist:
                try:
                    record = SecurityRateLimit.objects.create(key=key, window_started_at=now, attempts=0)
                except IntegrityError:
                    record = SecurityRateLimit.objects.select_for_update().get(key=key)
            if record.window_started_at <= now - timedelta(minutes=window_minutes):
                record.window_started_at = now
                record.attempts = 0
            if record.attempts >= limit:
                record.save(update_fields=["window_started_at", "attempts", "updated_at"])
                return True
            record.attempts += 1
            record.save(update_fields=["window_started_at", "attempts", "updated_at"])
    return False


def active_membership(request):
    estate_id = request.session.get("active_estate_id")
    membership = EstateMembership.objects.filter(
        user=request.user, status=EstateMembership.Status.APPROVED, estate_id=estate_id
    ).select_related("estate").first()
    if membership:
        # The estate membership is authoritative. The Director group may restore
        # a Director account, but it must never demote anyone.
        has_director_group = request.user.groups.filter(name__iexact="Director").exists()
        if has_director_group and membership.role != EstateMembership.Role.DIRECTOR:
            previous_role = membership.role
            membership.role = EstateMembership.Role.DIRECTOR
            membership.save(update_fields=["role", "updated_at"])
            logger.info(
                "event=director_role_synced user_id=%s estate_id=%s previous_role=%s",
                request.user.pk,
                membership.estate_id,
                previous_role,
            )
        # Safe legacy backfill: before multi-estate support, records had no estate.
        # Only attach them automatically while a single estate exists.
        if Estate.objects.count() == 1:
            CommunityIssue.objects.filter(estate__isnull=True).update(estate=membership.estate)
            Complaint.objects.filter(estate__isnull=True).update(estate=membership.estate)
    return membership


def is_case_worker(user, estate=None):
    if estate:
        return EstateMembership.objects.filter(user=user, estate=estate, status=EstateMembership.Status.APPROVED, role=EstateMembership.Role.DIRECTOR).exists()
    return False


def notify_estate_directors(estate, actor, title, message, link):
    recipients = get_user_model().objects.filter(
        estate_memberships__estate=estate,
        estate_memberships__status=EstateMembership.Status.APPROVED,
        estate_memberships__role=EstateMembership.Role.DIRECTOR,
    ).exclude(pk=actor.pk).distinct()
    Notification.objects.bulk_create([
        Notification(recipient=recipient, estate=estate, title=title, message=message, link=link)
        for recipient in recipients
    ])


class EstateLoginView(LoginView):
    template_name = "registration/login.html"
    authentication_form = CaseInsensitiveAuthenticationForm
    redirect_authenticated_user = True

    def get_success_url(self):
        return reverse("estate_home")

    def form_valid(self, form):
        # Each login starts at estate selection; access is granted only after a choice.
        self.request.session.pop("active_estate_id", None)
        self.request.session.pop("active_message_partner_id", None)
        logger.info("event=login_succeeded user_id=%s", form.get_user().pk)
        return super().form_valid(form)

    def form_invalid(self, form):
        # Count only failed logins, so successful logins are never throttled.
        username = self.request.POST.get("username", "")
        if rate_limited(self.request, "login-failure", username, limit=5, window_minutes=15):
            form.add_error(None, "Too many unsuccessful login attempts. Please try again in 15 minutes.")
        return super().form_invalid(form)


def password_reset_request(request):
    form = PasswordResetRequestForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        email = form.cleaned_data["email"]
        if rate_limited(request, "password-reset-request", email, limit=3, window_minutes=15):
            messages.error(request, "Too many verification-code requests. Please try again in 15 minutes.")
            return redirect("password_reset_request")
        user = get_user_model().objects.filter(email__iexact=email, is_active=True).first()
        request.session.pop("password_reset_otp_id", None)
        request.session.pop("password_reset_user_id", None)
        if user:
            code = f"{secrets.randbelow(1_000_000):06d}"
            with transaction.atomic():
                # Lock this user's prior OTP rows before replacing them.
                list(PasswordResetOTP.objects.select_for_update().filter(user=user, used_at__isnull=True))
                PasswordResetOTP.objects.filter(user=user, used_at__isnull=True).delete()
                otp = PasswordResetOTP.objects.create(
                    user=user,
                    code_hash=make_password(code),
                    expires_at=timezone.now() + timedelta(minutes=10),
                )
            request.session["password_reset_otp_id"] = otp.pk
            request.session["password_reset_user_id"] = user.pk
            try:
                send_mail(
                    "Your EstateVoice password reset code",
                    f"Your verification code is {code}. It expires in 10 minutes. If you did not request this, you can ignore this email.",
                    None,
                    [user.email],
                    fail_silently=False,
                )
            except Exception:
                otp.delete()
                request.session.pop("password_reset_otp_id", None)
                request.session.pop("password_reset_user_id", None)
                logger.exception("event=password_reset_otp_email_failed user_id=%s", user.pk)
                messages.error(request, "We could not send a verification code. Please try again later.")
                return redirect("password_reset_request")
            logger.info("event=password_reset_otp_sent user_id=%s", user.pk)
        else:
            logger.warning("event=password_reset_requested_unknown_email")
            messages.success(request, "If that email address has an account, we have sent a verification code.")
            return redirect("password_reset_request")
        messages.success(request, "If that email address has an account, we have sent a verification code.")
        return redirect("password_reset_verify")
    return render(request, "registration/password_reset_request.html", {"form": form})


def password_reset_verify(request):
    otp_id = request.session.get("password_reset_otp_id")
    user_id = request.session.get("password_reset_user_id")
    if not otp_id or not user_id:
        messages.error(request, "Request a new verification code to continue.")
        return redirect("password_reset_request")
    otp = PasswordResetOTP.objects.filter(pk=otp_id, user_id=user_id, used_at__isnull=True).first()
    if not otp or otp.expires_at <= timezone.now() or otp.attempts >= 5:
        request.session.pop("password_reset_otp_id", None)
        request.session.pop("password_reset_user_id", None)
        messages.error(request, "This verification code has expired. Request a new one.")
        return redirect("password_reset_request")
    form = PasswordResetOTPForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        if rate_limited(request, "password-reset-verify", str(user_id), limit=10, window_minutes=15):
            form.add_error("code", "Too many verification attempts. Request a new code later.")
        else:
            with transaction.atomic():
                otp = PasswordResetOTP.objects.select_for_update().filter(
                    pk=otp_id, user_id=user_id, used_at__isnull=True
                ).first()
                if not otp or otp.expires_at <= timezone.now() or otp.attempts >= 5:
                    request.session.pop("password_reset_otp_id", None)
                    request.session.pop("password_reset_user_id", None)
                    messages.error(request, "This verification code has expired. Request a new one.")
                    return redirect("password_reset_request")
                if check_password(form.cleaned_data["code"], otp.code_hash):
                    request.session["password_reset_verified_otp_id"] = otp.pk
                    logger.info("event=password_reset_otp_verified user_id=%s", user_id)
                    return redirect("password_reset_confirm")
                otp.attempts += 1
                otp.save(update_fields=["attempts"])
                form.add_error("code", "That verification code is not valid.")
                logger.warning("event=password_reset_otp_rejected user_id=%s attempts=%s", user_id, otp.attempts)
    return render(request, "registration/password_reset_verify.html", {"form": form})


def password_reset_confirm(request):
    otp_id = request.session.get("password_reset_verified_otp_id")
    user_id = request.session.get("password_reset_user_id")
    otp = PasswordResetOTP.objects.filter(pk=otp_id, user_id=user_id, used_at__isnull=True).select_related("user").first()
    if not otp or otp.expires_at <= timezone.now():
        messages.error(request, "Your reset session has expired. Request a new code.")
        return redirect("password_reset_request")
    form = PasswordResetConfirmForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            otp = PasswordResetOTP.objects.select_for_update().select_related("user").filter(
                pk=otp_id, user_id=user_id, used_at__isnull=True
            ).first()
            if not otp or otp.expires_at <= timezone.now():
                messages.error(request, "Your reset session has expired. Request a new code.")
                return redirect("password_reset_request")
            try:
                validate_password(form.cleaned_data["new_password1"], otp.user)
            except ValidationError as error:
                form.add_error("new_password1", error)
            else:
                otp.user.set_password(form.cleaned_data["new_password1"])
                otp.user.save(update_fields=["password"])
                otp.used_at = timezone.now()
                otp.save(update_fields=["used_at"])
                PasswordResetOTP.objects.filter(user=otp.user, used_at__isnull=True).exclude(pk=otp.pk).delete()
                for key in ("password_reset_otp_id", "password_reset_user_id", "password_reset_verified_otp_id"):
                    request.session.pop(key, None)
                logger.info("event=password_reset_completed user_id=%s", otp.user_id)
                messages.success(request, "Your password has been updated. You can now log in.")
                return redirect("login")
    return render(request, "registration/password_reset_confirm.html", {"form": form})


def home(request):
    if not request.user.is_authenticated:
        return render(request, "complaints/home.html")
    membership = active_membership(request)
    return render(request, "complaints/home.html", {
        "home_membership": membership,
        "home_is_director": bool(
            membership and membership.role == EstateMembership.Role.DIRECTOR
        ),
    })


def contact(request):
    return render(request, "complaints/contact.html")


@login_required
@require_GET
def profile(request):
    resident_profile = getattr(request.user, "resident_profile", None)
    return render(request, "registration/profile.html", {
        "profile_user": request.user,
        "resident_profile": resident_profile,
    })


def register(request):
    if request.user.is_authenticated:
        return redirect("estate_home")
    verified_email = request.session.get("registration_verified_email")
    verification = RegistrationEmailVerification.objects.filter(email=verified_email, verified_at__isnull=False).first() if verified_email else None
    if not verification or verification.verified_at < timezone.now() - timedelta(minutes=15):
        request.session.pop("registration_verified_email", None)
        messages.info(request, "Verify your email address before creating an account.")
        return redirect("registration_email_request")
    form = ResidentRegistrationForm(request.POST or None, initial={"email": verified_email})
    if request.method == "POST" and form.is_valid():
        if form.cleaned_data["email"] != verified_email:
            form.add_error("email", "Use the email address you verified.")
        elif get_user_model().objects.filter(email__iexact=verified_email).exists():
            form.add_error("email", "An account already exists for this email address.")
        else:
            verification = RegistrationEmailVerification.objects.filter(email=verified_email, verified_at__isnull=False).first()
            if not verification:
                form.add_error("email", "Verify your email address again to continue.")
            else:
                try:
                    with transaction.atomic():
                        user = form.save()
                        ResidentProfile.objects.create(
                            user=user,
                            requested_role=form.cleaned_data["requested_role"],
                            house_lane=form.cleaned_data["house_lane"],
                            house_number=form.cleaned_data["house_number"],
                            privacy_consent_at=timezone.now(),
                            privacy_notice_version="v1",
                        )
                except IntegrityError:
                    # The database constraint also covers two registrations
                    # submitted for the same address at the same time.
                    form.add_error("house_number", "An account is already registered for this house address.")
                else:
                    verification.delete()
                    request.session.pop("registration_verified_email", None)
                    login(request, user)
                    messages.success(request, "Your resident account has been created. Select an estate to request access.")
                    return redirect("estate_home")
    return render(request, "registration/register.html", {
        "form": form,
        "house_numbers_by_lane": {lane: list(numbers) for lane, (_, numbers) in LANE_NUMBERS.items()},
    })


def registration_email_request(request):
    request.session.pop("registration_verified_email", None)
    form = RegistrationEmailRequestForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        email = form.cleaned_data["email"]
        if rate_limited(request, "registration-email-request", email, limit=5, window_minutes=15):
            form.add_error("email", "Too many verification-code requests. Please try again in 15 minutes.")
        elif get_user_model().objects.filter(email__iexact=email).exists():
            form.add_error("email", "An account already exists for this email address.")
        else:
            code = f"{secrets.randbelow(1_000_000):06d}"
            defaults = {"code_hash": make_password(code), "expires_at": timezone.now() + timedelta(minutes=10), "verified_at": None, "attempts": 0}
            with transaction.atomic():
                verification = RegistrationEmailVerification.objects.select_for_update().filter(email=email).first()
                if verification:
                    for field, value in defaults.items():
                        setattr(verification, field, value)
                    verification.save(update_fields=[*defaults.keys()])
                else:
                    try:
                        RegistrationEmailVerification.objects.create(email=email, **defaults)
                    except IntegrityError:
                        verification = RegistrationEmailVerification.objects.select_for_update().get(email=email)
                        for field, value in defaults.items():
                            setattr(verification, field, value)
                        verification.save(update_fields=[*defaults.keys()])
            request.session["registration_email_pending"] = email
            send_mail("Your EstateVoice registration code", f"Your verification code is {code}. It expires in 10 minutes.", None, [email])
            return redirect("registration_email_verify")
    return render(request, "registration/registration_email_request.html", {"form": form})


def registration_email_verify(request):
    email = request.session.get("registration_email_pending")
    if not email:
        return redirect("registration_email_request")
    form = PasswordResetOTPForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        if rate_limited(request, "registration-email-verify", email, limit=10, window_minutes=15):
            form.add_error("code", "Too many verification attempts. Request a new code later.")
        else:
            with transaction.atomic():
                verification = RegistrationEmailVerification.objects.select_for_update().filter(
                    email=email, verified_at__isnull=True
                ).first()
                if verification and verification.expires_at > timezone.now() and verification.attempts < 5 and check_password(form.cleaned_data["code"], verification.code_hash):
                    verification.verified_at = timezone.now()
                    verification.save(update_fields=["verified_at"])
                    request.session["registration_verified_email"] = email
                    request.session.pop("registration_email_pending", None)
                    return redirect("register")
                if verification:
                    verification.attempts += 1
                    verification.save(update_fields=["attempts"])
                form.add_error("code", "That verification code is not valid or has expired.")
    return render(request, "registration/registration_email_verify.html", {"form": form, "email": email})


def registration_consent(request):
    return render(request, "registration/consent.html")


@require_GET
def username_availability(request):
    username = request.GET.get("username", "").strip().lower()
    if rate_limited(request, "username-availability", username or "empty", limit=30, window_minutes=1):
        return JsonResponse({"available": False, "message": "Too many checks. Please wait a minute."}, status=429)
    if len(username) < 3:
        return JsonResponse({"available": False, "message": "Enter at least 3 characters."})
    exists = get_user_model().objects.filter(username__iexact=username).exists()
    return JsonResponse({
        "available": not exists,
        "message": "Username is available." if not exists else "That username is already in use. Try another one.",
    })


def staff_required(view):
    def wrapped(request, *args, **kwargs):
        membership = active_membership(request)
        if not membership:
            logger.warning("event=director_access_denied reason=no_active_membership user_id=%s", request.user.pk)
            return redirect("estate_home")
        if membership.role != EstateMembership.Role.DIRECTOR:
            logger.warning(
                "event=director_access_denied reason=wrong_role user_id=%s estate_id=%s role=%s",
                request.user.pk,
                membership.estate_id,
                membership.role,
            )
            return HttpResponseForbidden("This area is for Directors only.")
        logger.debug("event=director_access_granted user_id=%s estate_id=%s", request.user.pk, membership.estate_id)
        request.active_membership = membership
        request.estate = membership.estate
        return view(request, *args, **kwargs)
    return login_required(wrapped)


def resident_required(view):
    def wrapped(request, *args, **kwargs):
        membership = active_membership(request)
        if not membership:
            return redirect("estate_home")
        if membership.role != EstateMembership.Role.RESIDENT:
            return HttpResponseForbidden("Resident actions are not available to Director accounts.")
        request.active_membership = membership
        request.estate = membership.estate
        return view(request, *args, **kwargs)
    return login_required(wrapped)


def resident_or_director_required(view):
    """Allow personal case actions for residents and Directors in their active estate."""
    def wrapped(request, *args, **kwargs):
        membership = active_membership(request)
        if not membership:
            return redirect("estate_home")
        if membership.role not in {
            EstateMembership.Role.RESIDENT,
            EstateMembership.Role.DIRECTOR,
        }:
            return HttpResponseForbidden("Personal case actions are not available to this account.")
        request.active_membership = membership
        request.estate = membership.estate
        return view(request, *args, **kwargs)
    return login_required(wrapped)


def estate_required(view):
    def wrapped(request, *args, **kwargs):
        membership = active_membership(request)
        if not membership:
            return redirect("estate_home")
        request.active_membership = membership
        request.estate = membership.estate
        return view(request, *args, **kwargs)
    return login_required(wrapped)


@login_required
def estate_home(request):
    memberships = EstateMembership.objects.filter(user=request.user).select_related("estate")
    joined = memberships.filter(status=EstateMembership.Status.APPROVED)
    pending = memberships.filter(status=EstateMembership.Status.PENDING)
    rejected = memberships.filter(status=EstateMembership.Status.REJECTED)
    requested_ids = set(memberships.values_list("estate_id", flat=True))
    available_estates = Estate.objects.exclude(id__in=requested_ids)
    return render(request, "complaints/estate_home.html", {"joined": joined, "pending": pending, "rejected": rejected, "available_estates": available_estates, "all_estates": Estate.objects.all()})


@login_required
def create_estate(request):
    if not request.user.is_staff:
        return HttpResponseForbidden("Only administrators can create estates.")
    form = EstateForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        estate = form.save()
        # The person establishing an estate is its first Director.
        EstateMembership.objects.create(
            estate=estate,
            user=request.user,
            role=EstateMembership.Role.DIRECTOR,
            status=EstateMembership.Status.APPROVED,
        )
        request.session["active_estate_id"] = estate.pk
        logger.info("event=estate_created user_id=%s estate_id=%s", request.user.pk, estate.pk)
        messages.success(request, f"{estate.name} was created. You are its first Director.")
        return redirect("community_issues")
    return render(request, "complaints/create_estate.html", {"form": form})


@login_required
@require_POST
def request_estate_join(request, pk):
    estate = get_object_or_404(Estate, pk=pk)
    membership, created = EstateMembership.objects.get_or_create(estate=estate, user=request.user)
    is_director_user = request.user.groups.filter(name__iexact="Director").exists()
    requested_role = getattr(request.user, "resident_profile", None)
    requested_role = requested_role.requested_role if requested_role else EstateMembership.Role.RESIDENT
    if is_director_user:
        requested_role = EstateMembership.Role.DIRECTOR
    if created:
        membership.role = requested_role
        membership.save(update_fields=["role", "updated_at"])
    if not created and membership.status == EstateMembership.Status.REJECTED:
        membership.status = EstateMembership.Status.PENDING
        membership.role = requested_role
        membership.save(update_fields=["status", "role", "updated_at"])
    estate_members = estate.memberships.filter(
        status=EstateMembership.Status.APPROVED,
        role=EstateMembership.Role.DIRECTOR,
    ).exclude(user=request.user).select_related("user")
    Notification.objects.bulk_create([Notification(recipient=item.user, estate=estate, title="Estate join request", message=f"{request.user.username} requested to join {estate.name}.", link=reverse("estate_join_requests")) for item in estate_members])
    messages.success(request, f"Join request sent again for {estate.name}." if not created else f"Join request sent for {estate.name}.")
    logger.info("event=estate_join_requested user_id=%s estate_id=%s membership_created=%s", request.user.pk, estate.pk, created)
    return redirect("estate_home")


@login_required
@require_POST
def select_estate(request, pk):
    membership = get_object_or_404(EstateMembership, user=request.user, estate_id=pk, status=EstateMembership.Status.APPROVED)
    request.session["active_estate_id"] = membership.estate_id
    return redirect("community_issues")


@staff_required
def estate_join_requests(request):
    requests = EstateMembership.objects.filter(
        estate=request.estate,
        status=EstateMembership.Status.PENDING,
    ).select_related("user", "user__resident_profile")
    return render(request, "complaints/estate_join_requests.html", {"requests": requests})


@staff_required
@require_POST
def respond_estate_join_request(request, pk, response):
    membership = get_object_or_404(EstateMembership, pk=pk, estate=request.estate, status=EstateMembership.Status.PENDING)
    if response not in {"approve", "reject"}:
        raise Http404("Response not found")
    membership.status = EstateMembership.Status.APPROVED if response == "approve" else EstateMembership.Status.REJECTED
    membership.save(update_fields=["status", "updated_at"])
    outcome = "approved" if response == "approve" else "rejected"
    Notification.objects.create(
        recipient=membership.user,
        estate=request.estate,
        title="Estate join request updated",
        message=f"Your request to join {request.estate.name} was {outcome} by {request.user.get_full_name() or request.user.username}.",
        link=reverse("community_issues"),
    )
    if response == "approve":
        director_name = request.user.get_full_name() or request.user.username
        approval_message = f"{membership.user.username}'s request to join {request.estate.name} was approved by {director_name}."
        directors = EstateMembership.objects.filter(
            estate=request.estate,
            status=EstateMembership.Status.APPROVED,
            role=EstateMembership.Role.DIRECTOR,
        ).select_related("user")
        Notification.objects.bulk_create([
            Notification(
                recipient=director.user,
                estate=request.estate,
                title="Estate join request approved",
                message=approval_message,
                link=reverse("estate_join_requests"),
            )
            for director in directors
        ])
    return redirect("estate_join_requests")


def resident_queryset():
    return get_user_model().objects.filter(is_active=True, is_staff=False).exclude(
        groups__name__in=["Director", "DGM"]
    ).distinct()


def connectable_user_queryset(estate):
    return get_user_model().objects.filter(
        is_active=True,
        is_superuser=False,
        estate_memberships__estate=estate,
        estate_memberships__status=EstateMembership.Status.APPROVED,
    ).distinct()


def connection_between(user, other, estate):
    return ResidentConnection.objects.filter(
        Q(sender=user, recipient=other) | Q(sender=other, recipient=user), estate=estate
    ).first()


@estate_required
def community_issues(request):
    selected_filter = request.GET.get("status", "all")
    issue_query = request.GET.get("q", "").strip()
    issues = CommunityIssue.objects.filter(published=True, estate=request.estate)
    if selected_filter == "open":
        issues = issues.filter(status__in=["submitted", "acknowledged", "assigned"])
    elif selected_filter == "progress":
        issues = issues.filter(status__in=["in_progress", "awaiting_resident", "escalated"])
    elif selected_filter == "closed":
        issues = issues.filter(status__in=["resolved", "closed"])
    elif selected_filter != "all":
        selected_filter = "all"
    if issue_query:
        issue_id = issue_query.removeprefix("CI-").removeprefix("ci-")
        if issue_query.lower() not in {"ci", "ci-"}:
            search_filter = Q(title__icontains=issue_query) | Q(area__icontains=issue_query) | Q(summary__icontains=issue_query)
            if issue_id.isdigit():
                search_filter |= Q(pk=int(issue_id))
            issues = issues.filter(search_filter)
    issues = issues.select_related("raised_by").annotate(
        likes_total=Count("reactions", filter=Q(reactions__kind=CommunityReaction.Kind.LIKE), distinct=True),
        comments_total=Count("comments", filter=Q(comments__is_approved=True), distinct=True),
        latest_comment_at=Max("comments__created_at", filter=Q(comments__is_approved=True)),
        latest_update_at=Max("updates__created_at"),
    ).annotate(
        latest_activity=Greatest(
            "updated_at",
            Coalesce("latest_comment_at", "created_at"),
            Coalesce("latest_update_at", "created_at"),
            output_field=CommunityIssue._meta.get_field("updated_at"),
        ),
    ).prefetch_related("updates", "reports__reported_by").order_by("-latest_activity", "-pk")
    total_issues = issues.count()
    page_obj = Paginator(issues, 20).get_page(request.GET.get("page"))
    my_reactions = {}
    if request.user.is_authenticated:
        my_reactions = {r.issue_id: r.kind for r in CommunityReaction.objects.filter(user=request.user, issue__in=page_obj.object_list)}
    director_members = EstateMembership.objects.filter(
        estate=request.estate,
        status=EstateMembership.Status.APPROVED,
        role=EstateMembership.Role.DIRECTOR,
    ).select_related("user").order_by("user__username")
    return render(request, "complaints/community.html", {
        "issues": page_obj,
        "page_obj": page_obj,
        "total_issues": total_issues,
        "comment_form": CommentForm(),
        "my_reactions": my_reactions,
        "selected_filter": selected_filter,
        "issue_query": issue_query,
        "director_members": director_members,
    })


@resident_or_director_required
def dashboard(request):
    return render(request, "complaints/dashboard.html", {
        "my_complaints": Complaint.objects.filter(raised_by=request.user, estate=request.estate),
        "my_community_issues": CommunityIssue.objects.filter(
            raised_by=request.user,
            estate=request.estate,
        ).order_by("-updated_at"),
        "my_reported_issues": CommunityIssue.objects.filter(
            estate=request.estate, reports__reported_by=request.user,
        ).distinct().order_by("-updated_at"),
    })


@resident_or_director_required
def raise_complaint(request):
    form = ComplaintForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        if rate_limited(request, "private-case-create", str(request.user.pk), limit=5, window_minutes=60):
            messages.error(request, "Too many private-case submissions. Please try again later.")
            return redirect("raise_complaint")
        complaint = form.save(commit=False)
        complaint.raised_by = request.user
        complaint.estate = request.estate
        complaint.save()
        notify_estate_directors(
            request.estate,
            request.user,
            "New private case",
            f"{complaint.category} was posted in {complaint.location}.",
            reverse("staff_case_detail", kwargs={"pk": complaint.pk}),
        )
        logger.info(
            "event=private_case_created complaint_id=%s user_id=%s estate_id=%s",
            complaint.pk,
            request.user.pk,
            request.estate.pk,
        )
        messages.success(request, f"Your private case {complaint.reference} was submitted.")
        return redirect("complaint_detail", pk=complaint.pk)
    return render(request, "complaints/raise_complaint.html", {"form": form})


@resident_or_director_required
def edit_complaint(request, pk):
    complaint = get_object_or_404(
        Complaint,
        pk=pk,
        estate=request.estate,
        raised_by=request.user,
    )
    if complaint.status != Status.SUBMITTED:
        return HttpResponseForbidden("This case can no longer be edited.")
    form = ComplaintForm(request.POST or None, instance=complaint)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Your private case was updated.")
        return redirect("dashboard")
    return render(request, "complaints/edit_complaint.html", {"form": form, "complaint": complaint})


@resident_or_director_required
@require_POST
def delete_complaint(request, pk):
    complaint = get_object_or_404(
        Complaint,
        pk=pk,
        estate=request.estate,
        raised_by=request.user,
    )
    if complaint.status != Status.SUBMITTED:
        return HttpResponseForbidden("This case can no longer be deleted.")
    complaint.delete()
    messages.success(request, "Your private case was deleted.")
    return redirect("dashboard")


@resident_or_director_required
@require_POST
def reopen_complaint(request, pk):
    complaint = get_object_or_404(Complaint, pk=pk, estate=request.estate, raised_by=request.user, status__in=[Status.RESOLVED, Status.CLOSED])
    complaint.status = Status.SUBMITTED
    complaint.save(update_fields=["status", "updated_at"])
    is_director = EstateMembership.objects.filter(user=request.user, estate=request.estate, status=EstateMembership.Status.APPROVED, role=EstateMembership.Role.DIRECTOR).exists()
    actor_label = "Director" if is_director else "Resident"
    ComplaintUpdate.objects.create(complaint=complaint, author=request.user, message=f"{actor_label} {request.user.username} reopened this case.", status=complaint.status)
    notify_estate_directors(request.estate, request.user, "Issue reopened", f"{complaint.reference} was reopened by {actor_label.lower()} {request.user.username}.", reverse("staff_case_detail", kwargs={"pk": complaint.pk}))
    messages.success(request, "Your private case was reopened.")
    return redirect("dashboard")


@resident_or_director_required
def raise_community_issue(request):
    form = CommunityIssueForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        if rate_limited(request, "community-issue-create", str(request.user.pk), limit=10, window_minutes=60):
            messages.error(request, "Too many community-issue submissions. Please try again later.")
            return redirect("raise_community_issue")
        issue = form.save(commit=False)
        issue.raised_by = request.user
        issue.estate = request.estate
        issue.published = True
        issue.save()
        notify_estate_directors(request.estate, request.user, "New community issue", f"{issue.title} was posted in {issue.area}.", f"{reverse('community_issues')}#issue-{issue.pk}")
        messages.success(request, "Your community issue is now visible on the shared board.")
        return redirect("community_issues")
    return render(request, "complaints/raise_community_issue.html", {"form": form})


@estate_required
def edit_community_issue(request, pk):
    issue = get_object_or_404(
        CommunityIssue,
        pk=pk,
        estate=request.estate,
        raised_by=request.user,
    )
    if issue.status != Status.SUBMITTED or issue.picked_at is not None:
        return HttpResponseForbidden("This issue can no longer be edited.")
    original_values = {
        "title": issue.title,
        "area": issue.area,
        "summary": issue.summary,
        "show_author": issue.show_author,
    }
    form = CommunityIssueForm(request.POST or None, request.FILES or None, instance=issue)
    if request.method == "POST" and form.is_valid():
        changed_labels = {
            "title": "Title",
            "area": "Location",
            "summary": "Description",
            "show_author": "Public author setting",
        }
        changes = []
        for field_name in form.changed_data:
            if field_name not in changed_labels:
                continue
            previous = original_values[field_name]
            updated = form.cleaned_data[field_name]
            if field_name == "show_author":
                previous = "Shown" if previous else "Hidden"
                updated = "Shown" if updated else "Hidden"
            changes.append(f'User updated {changed_labels[field_name]} from “{previous}” to “{updated}”.')
        form.save()
        if changes:
            CommunityIssueUpdate.objects.create(
                issue=issue,
                author=request.user,
                message=" ".join(changes),
                status=issue.status,
                activity_type=CommunityIssueUpdate.ActivityType.DETAILS,
            )
        messages.success(request, "Your community issue was updated.")
        return redirect("community_issues")
    return render(request, "complaints/edit_community_issue.html", {"form": form, "issue": issue})


@estate_required
@require_POST
def delete_community_issue(request, pk):
    issue = get_object_or_404(
        CommunityIssue,
        pk=pk,
        estate=request.estate,
        raised_by=request.user,
    )
    if issue.status != Status.SUBMITTED or issue.picked_at is not None:
        return HttpResponseForbidden("This issue can no longer be deleted.")
    issue.delete()
    messages.success(request, "Your community issue was deleted.")
    return redirect("community_issues")


@estate_required
@require_POST
def reopen_community_issue(request, pk):
    issue = get_object_or_404(CommunityIssue, pk=pk, estate=request.estate, raised_by=request.user, status__in=[Status.RESOLVED, Status.CLOSED])
    issue.status = Status.SUBMITTED
    issue.closed_at = None
    issue.picked_at = None
    issue.assigned_to = None
    issue.save(update_fields=["status", "closed_at", "picked_at", "assigned_to", "updated_at"])
    is_director = EstateMembership.objects.filter(user=request.user, estate=request.estate, status=EstateMembership.Status.APPROVED, role=EstateMembership.Role.DIRECTOR).exists()
    actor_label = "Director" if is_director else "Resident"
    CommunityIssueUpdate.objects.create(issue=issue, author=request.user, message=f"{actor_label} {request.user.username} reopened this issue.", status=issue.status)
    notify_estate_directors(request.estate, request.user, "Issue reopened", f"{issue.title} was reopened by {actor_label.lower()} {request.user.username}.", f"{reverse('community_issues')}#issue-{issue.pk}")
    messages.success(request, "Your community issue was reopened.")
    return redirect("dashboard")


@login_required
def complaint_detail(request, pk):
    membership = active_membership(request)
    if not membership:
        return redirect("estate_home")
    complaint = get_object_or_404(Complaint.objects.prefetch_related("updates__author"), pk=pk, estate=membership.estate)
    if complaint.raised_by_id != request.user.id and membership.role != EstateMembership.Role.DIRECTOR:
        raise Http404("Case not found")  # Does not disclose that a private case exists.
    return render(request, "complaints/complaint_detail.html", {"complaint": complaint})


@login_required
@estate_required
def add_community_comment(request, pk):
    issue = get_object_or_404(CommunityIssue, pk=pk, published=True, estate=request.estate)
    if request.method != "POST":
        return redirect("community_issues")
    form = CommentForm(request.POST)
    if form.is_valid():
        if rate_limited(request, "community-comment", str(request.user.pk), limit=10, window_minutes=1):
            messages.error(request, "Too many comments. Please wait a minute.")
            return redirect("community_issues")
        comment = form.save(commit=False)
        comment.issue = issue
        comment.author = request.user
        comment.is_approved = True
        comment.save()
        if issue.raised_by_id and issue.raised_by_id != request.user.id:
            Notification.objects.create(
                recipient=issue.raised_by,
                title="New comment on your issue",
                message=f"{request.user.username} commented on “{issue.title}”.",
                link=f"{reverse('community_issues')}#issue-{issue.pk}",
            )
        notify_estate_directors(request.estate, request.user, "New comment on community issue", f"{request.user.username} commented on {issue.title}.", f"{reverse('community_issues')}#issue-{issue.pk}")
        if request.headers.get("X-Requested-With") == "XMLHttpRequest":
            return JsonResponse({
                "author": comment.author.username,
                "message": comment.message,
                "count": issue.comments.filter(is_approved=True).count(),
            })
        messages.info(request, "Your comment is now visible on this post.")
    return redirect("community_issues")


@login_required
@estate_required
@require_POST
def react_to_community_issue(request, pk, kind):
    if kind not in CommunityReaction.Kind.values:
        raise Http404("Reaction not found")
    if rate_limited(request, "community-reaction", str(request.user.pk), limit=30, window_minutes=1):
        messages.error(request, "Too many reactions. Please wait a minute.")
        return redirect("community_issues")
    issue = get_object_or_404(CommunityIssue, pk=pk, published=True, estate=request.estate)
    reaction, created = CommunityReaction.objects.get_or_create(issue=issue, user=request.user, defaults={"kind": kind})
    if not created and reaction.kind == kind:
        reaction.delete()
    elif not created:
        reaction.kind = kind
        reaction.save(update_fields=["kind", "updated_at"])
    if created and issue.raised_by_id and issue.raised_by_id != request.user.id:
        Notification.objects.create(
            recipient=issue.raised_by,
            title="New reaction on your issue",
            message=f"{request.user.username} liked “{issue.title}”.",
            link=f"{reverse('community_issues')}#issue-{issue.pk}",
        )
    if created:
        notify_estate_directors(request.estate, request.user, "New reaction on community issue", f"{request.user.username} reacted to {issue.title}.", f"{reverse('community_issues')}#issue-{issue.pk}")
    return redirect("community_issues")


@login_required
@estate_required
@require_POST
def share_community_issue(request, pk):
    if rate_limited(request, "community-share", str(request.user.pk), limit=10, window_minutes=1):
        if request.headers.get("X-Requested-With") == "XMLHttpRequest":
            return JsonResponse({"error": "Too many shares. Please wait a minute."}, status=429)
        messages.error(request, "Too many shares. Please wait a minute.")
        return redirect("community_issues")
    issue = get_object_or_404(CommunityIssue, pk=pk, published=True, estate=request.estate)
    CommunityIssue.objects.filter(pk=issue.pk).update(share_count=F("share_count") + 1)
    issue.refresh_from_db(fields=["share_count"])
    if issue.raised_by_id and issue.raised_by_id != request.user.id:
        Notification.objects.create(
            recipient=issue.raised_by,
            title="Your issue was shared",
            message=f"{request.user.username} shared “{issue.title}”.",
            link=f"{reverse('community_issues')}#issue-{issue.pk}",
        )
    notify_estate_directors(request.estate, request.user, "Community issue shared", f"{request.user.username} shared {issue.title}.", f"{reverse('community_issues')}#issue-{issue.pk}")
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return JsonResponse({"share_count": issue.share_count})
    return redirect("community_issues")


@login_required
@estate_required
@require_POST
def report_community_issue(request, pk):
    if rate_limited(request, "community-report", str(request.user.pk), limit=10, window_minutes=60):
        messages.error(request, "Too many reports. Please try again later.")
        return redirect("community_issues")
    issue = get_object_or_404(CommunityIssue, pk=pk, published=True, estate=request.estate)
    reporter_profile = getattr(request.user, "resident_profile", None)
    if reporter_profile:
        household_user_ids = ResidentProfile.objects.filter(
            house_lane=reporter_profile.house_lane,
            house_number=reporter_profile.house_number,
        ).values_list("user_id", flat=True)
        household_already_reported = CommunityReport.objects.filter(
            issue=issue,
            reported_by_id__in=household_user_ids,
        ).exists()
        if household_already_reported:
            messages.info(request, "This post has already been reported from your household.")
            return redirect("community_issues")
    _, created = CommunityReport.objects.get_or_create(issue=issue, reported_by=request.user)
    if created:
        notify_estate_directors(request.estate, request.user, "Community issue reported", f"{request.user.username} reported the post: {issue.title}.", f"{reverse('community_issues')}#issue-{issue.pk}")
    messages.info(request, "Thanks. Directors have been asked to review this post." if created else "You already reported this post.")
    return redirect("community_issues")


@login_required
@require_POST
def edit_community_comment(request, pk):
    comment = get_object_or_404(CommunityComment, pk=pk, author=request.user)
    message = request.POST.get("message", "").strip()
    if not message:
        return JsonResponse({"error": "A comment cannot be empty."}, status=400)
    comment.message = message
    comment.save(update_fields=["message"])
    return JsonResponse({"message": comment.message})


@login_required
@require_POST
def delete_community_comment(request, pk):
    comment = get_object_or_404(CommunityComment, pk=pk, author=request.user)
    issue = comment.issue
    comment.delete()
    return JsonResponse({"count": issue.comments.filter(is_approved=True).count()})


@staff_required
def staff_notifications(request):
    notifications = request.user.estatevoice_notifications.all()
    return render(request, "complaints/staff_notifications.html", {"notifications": notifications})


@login_required
def user_notifications(request):
    # Opening the bell is the acknowledgement action for normal notifications.
    request.user.estatevoice_notifications.filter(is_read=False).exclude(
        title="New direct message"
    ).update(is_read=True)
    notifications = request.user.estatevoice_notifications.exclude(title="New direct message")
    return render(request, "complaints/staff_notifications.html", {"notifications": notifications})


@login_required
@require_POST
def mark_user_notifications_read(request):
    request.user.estatevoice_notifications.filter(is_read=False).exclude(title="New direct message").update(is_read=True)
    return redirect("user_notifications")


@staff_required
@require_POST
def mark_notifications_read(request):
    request.user.estatevoice_notifications.filter(is_read=False).update(is_read=True)
    return redirect("staff_notifications")


@staff_required
def staff_dashboard(request):
    is_dgm_only = request.user.groups.filter(name="DGM").exists() and not request.user.groups.filter(name="Director").exists() and not request.user.is_staff
    cases = Complaint.objects.filter(estate=request.estate).select_related("raised_by", "assigned_to")
    if is_dgm_only:
        cases = cases.filter(Q(status="escalated") | Q(assigned_to=request.user))
    # Repair older report notifications that were created before they linked
    # directly to the reported community post.
    report_notifications = request.user.estatevoice_notifications.filter(
        estate=request.estate,
        title="Community issue reported",
    )
    for notification in report_notifications:
        marker = " reported the post: "
        if marker not in notification.message:
            continue
        issue_title = notification.message.split(marker, 1)[1].rstrip(".")
        reported_issue = CommunityIssue.objects.filter(
            estate=request.estate,
            title=issue_title,
        ).first()
        if reported_issue:
            notification.reported_issue_id = reported_issue.pk
            correct_link = f"{reverse('community_issues')}#issue-{reported_issue.pk}"
            if notification.link != correct_link:
                notification.link = correct_link
                notification.save(update_fields=["link"])
    return render(request, "complaints/staff_dashboard.html", {
        "case_queue": cases.exclude(status="closed")[:12],
        "reported_issues": CommunityIssue.objects.filter(
            estate=request.estate,
            reports__isnull=False,
        ).annotate(report_total=Count("reports")).prefetch_related("reports__reported_by").distinct()[:8],
        "recent_community_issues": CommunityIssue.objects.filter(estate=request.estate, published=True).select_related("raised_by")[:8],
        "unread_notifications": request.user.estatevoice_notifications.filter(is_read=False)[:6],
        "is_dgm_only": is_dgm_only,
    })


@staff_required
def staff_all_records(request, section):
    if section == "cases":
        records = Complaint.objects.filter(estate=request.estate).select_related("raised_by", "assigned_to").order_by("-created_at")
        selected_status = request.GET.get("status", "all")
        if selected_status in {"submitted", "in_progress", "resolved", "closed"}:
            records = records.filter(status=selected_status)
        start_date = parse_date(request.GET.get("start_date", ""))
        end_date = parse_date(request.GET.get("end_date", ""))
        if start_date:
            records = records.filter(created_at__date__gte=start_date)
        if end_date:
            records = records.filter(created_at__date__lte=end_date)
        template = "complaints/staff_all_cases.html"
    elif section == "reported":
        records = CommunityIssue.objects.filter(
            estate=request.estate, reports__isnull=False
        ).annotate(report_total=Count("reports")).prefetch_related("reports__reported_by").distinct()
        template = "complaints/staff_all_reported.html"
    elif section == "community":
        records = CommunityIssue.objects.filter(
            estate=request.estate, published=True
        ).select_related("raised_by").order_by("-created_at")
        selected_status = request.GET.get("status", "all")
        if selected_status in {"submitted", "in_progress", "resolved", "closed"}:
            records = records.filter(status=selected_status)
        start_date = parse_date(request.GET.get("start_date", ""))
        end_date = parse_date(request.GET.get("end_date", ""))
        if start_date:
            records = records.filter(created_at__date__gte=start_date)
        if end_date:
            records = records.filter(created_at__date__lte=end_date)
        template = "complaints/staff_all_community.html"
    else:
        raise Http404("Staff section not found")
    total_records = records.count()
    if section == "cases":
        records = Paginator(records, 20).get_page(request.GET.get("page"))
    return render(request, template, {
        "records": records,
        "page_obj": records if section == "cases" else None,
        "total_records": total_records,
        "selected_status": request.GET.get("status", "all"),
        "start_date": request.GET.get("start_date", ""),
        "end_date": request.GET.get("end_date", ""),
    })


@staff_required
def staff_case_detail(request, pk):
    complaint = get_object_or_404(Complaint.objects.select_related("raised_by", "assigned_to").prefetch_related("updates__author"), pk=pk, estate=request.estate)
    if complaint.status in {Status.RESOLVED, Status.CLOSED} and request.method == "POST":
        return HttpResponseForbidden("Resolved or closed cases cannot be edited.")
    is_dgm_only = request.user.groups.filter(name="DGM").exists() and not request.user.groups.filter(name="Director").exists() and not request.user.is_staff
    if is_dgm_only and complaint.status != "escalated" and complaint.assigned_to_id != request.user.id:
        raise Http404("Case not found")
    if request.method == "POST":
        form = StaffCaseUpdateForm(request.POST, estate=request.estate)
        if form.is_valid():
            previous_status = complaint.status
            previous_assignee_id = complaint.assigned_to_id
            new_status = form.cleaned_data["status"]
            selected_assignee = form.cleaned_data["assigned_to"]
            new_assignee = form.cleaned_data["assigned_to"]
            if not selected_assignee:
                new_assignee = complaint.assigned_to
            complaint.status = new_status
            complaint.assigned_to = new_assignee
            complaint.save(update_fields=["status", "assigned_to", "updated_at"])
            message = form.cleaned_data["message"].strip()
            activity = []
            if previous_status != new_status:
                activity.append(f"status changed to {complaint.get_status_display()}")
            if previous_assignee_id != complaint.assigned_to_id:
                activity.append(f"assigned to {complaint.assigned_to.username}" if complaint.assigned_to else "assignment removed")
            activity_text = "; ".join(activity).capitalize() + "." if activity else ""
            log_message = f"{activity_text}\nDirector comment: {message}".strip() if message else activity_text
            if log_message:
                ComplaintUpdate.objects.create(complaint=complaint, author=request.user, message=log_message, status=complaint.status)
            if activity:
                Notification.objects.create(
                    recipient=complaint.raised_by,
                    estate=complaint.estate,
                    title="Director updated your issue",
                    message=f"{complaint.reference}: {complaint.get_status_display()}.",
                    link=reverse("complaint_detail", kwargs={"pk": complaint.pk}),
                )
                logger.info("event=private_case_notification_sent complaint_id=%s recipient_id=%s", complaint.pk, complaint.raised_by_id)
            messages.success(request, "Case assignment and status were updated.")
            return redirect("staff_case_detail", pk=complaint.pk)
    else:
        form = StaffCaseUpdateForm(initial={"status": complaint.status, "assigned_to": complaint.assigned_to}, estate=request.estate)
    return render(request, "complaints/staff_case_detail.html", {"complaint": complaint, "form": form, "is_closed": complaint.status in {Status.RESOLVED, Status.CLOSED}})


@estate_required
def track_community_issue(request, pk):
    issue = get_object_or_404(CommunityIssue.objects.prefetch_related("updates__author"), pk=pk, published=True, estate=request.estate)
    return render(request, "complaints/track_community_issue.html", {"issue": issue})


@staff_required
def staff_community_issue_detail(request, pk):
    issue = get_object_or_404(
        CommunityIssue.objects.prefetch_related("updates__author"),
        pk=pk,
        estate=request.estate,
    )
    if issue.status in {Status.RESOLVED, Status.CLOSED} and request.method == "POST":
        return HttpResponseForbidden("Resolved or closed community issues cannot be edited.")
    if request.method == "POST":
        form = StaffCommunityIssueUpdateForm(request.POST, estate=request.estate)
        if form.is_valid():
            new_status = form.cleaned_data["status"]
            selected_assignee = form.cleaned_data["assigned_to"]
            if not selected_assignee:
                selected_assignee = issue.assigned_to
            picked_now = issue.picked_at is None and new_status in {"in_progress", "awaiting_resident", "escalated", "resolved", "closed"}
            if picked_now:
                issue.picked_at = timezone.now()
                issue.assigned_to = selected_assignee or request.user
            elif selected_assignee:
                issue.assigned_to = selected_assignee
            if new_status in {"resolved", "closed"} and issue.closed_at is None:
                issue.closed_at = timezone.now()
            elif new_status not in {"resolved", "closed"}:
                issue.closed_at = None
            issue.status = new_status
            issue.save(update_fields=["status", "assigned_to", "picked_at", "closed_at", "updated_at"])
            update_message = form.cleaned_data["message"].strip()
            if not update_message:
                update_message = f"Status updated to {issue.get_status_display()}."
            CommunityIssueUpdate.objects.create(issue=issue, author=request.user, message=update_message, status=new_status)
            if issue.raised_by_id and issue.raised_by_id != request.user.id:
                Notification.objects.create(
                    recipient=issue.raised_by,
                    title="Director updated your issue",
                    message=f"{issue.title}: {issue.get_status_display()}.",
                    link=f"{reverse('community_issues')}#issue-{issue.pk}",
                )
            notify_estate_directors(issue.estate, request.user, "Community issue updated", f"{issue.title} was updated to {issue.get_status_display()}.", f"{reverse('community_issues')}#issue-{issue.pk}")
            messages.success(request, "Community issue status was updated.")
            return redirect("staff_community_issue_detail", pk=issue.pk)
    else:
        form = StaffCommunityIssueUpdateForm(initial={"status": issue.status, "assigned_to": issue.assigned_to_id}, estate=request.estate)
    return render(request, "complaints/staff_community_issue_detail.html", {"issue": issue, "form": form, "is_locked": issue.status in {Status.RESOLVED, Status.CLOSED}})


@estate_required
def resident_directory(request):
    query = request.GET.get("q", "").strip()
    residents = connectable_user_queryset(request.estate).exclude(pk=request.user.pk)
    if query:
        residents = residents.filter(
            Q(username__icontains=query)
            | Q(first_name__icontains=query)
            | Q(last_name__icontains=query)
        )[:20]
    else:
        residents = residents.none()
    connections = ResidentConnection.objects.filter(Q(sender=request.user) | Q(recipient=request.user), estate=request.estate)
    connection_map = {}
    for connection in connections:
        other_id = connection.recipient_id if connection.sender_id == request.user.id else connection.sender_id
        connection_map[other_id] = connection
    resident_rows = [(resident, connection_map.get(resident.pk)) for resident in residents]
    return render(request, "complaints/resident_directory.html", {"resident_rows": resident_rows, "query": query})


@estate_required
@require_POST
def send_connection_request(request, pk):
    if rate_limited(request, "connection-request", str(request.user.pk), limit=5, window_minutes=60):
        messages.error(request, "Too many connection requests. Please try again later.")
        return redirect("resident_directory")
    resident = get_object_or_404(connectable_user_queryset(request.estate), pk=pk)
    if resident.pk == request.user.pk:
        raise Http404("Resident not found")
    connection = connection_between(request.user, resident, request.estate)
    if connection and connection.status == ResidentConnection.Status.REJECTED:
        connection.sender = request.user
        connection.recipient = resident
        connection.status = ResidentConnection.Status.PENDING
        connection.save(update_fields=["sender", "recipient", "status", "updated_at"])
        Notification.objects.create(
            recipient=resident,
            title="New connection request",
            message=f"{request.user.username} sent you a new connection request.",
            link=reverse("resident_connections"),
        )
        messages.success(request, f"A new connection request was sent to {resident.username}.")
    elif connection:
        messages.info(request, "A connection request already exists for this resident.")
    else:
        ResidentConnection.objects.create(sender=request.user, recipient=resident, estate=request.estate)
        Notification.objects.create(
            recipient=resident,
            title="New connection request",
            message=f"{request.user.username} sent you a connection request.",
            link=reverse("resident_connections"),
        )
        messages.success(request, f"Connection request sent to {resident.username}.")
    return redirect("resident_directory")


@estate_required
def resident_connections(request):
    incoming = ResidentConnection.objects.filter(recipient=request.user, estate=request.estate, status=ResidentConnection.Status.PENDING).select_related("sender")
    accepted = ResidentConnection.objects.filter(
        Q(sender=request.user) | Q(recipient=request.user), estate=request.estate, status=ResidentConnection.Status.ACCEPTED
    ).select_related("sender", "recipient")
    contacts = [item.recipient if item.sender_id == request.user.id else item.sender for item in accepted]
    return render(request, "complaints/resident_connections.html", {"incoming": incoming, "contacts": contacts})


@estate_required
@require_POST
def respond_connection_request(request, pk, response):
    connection = get_object_or_404(ResidentConnection, pk=pk, recipient=request.user, estate=request.estate, status=ResidentConnection.Status.PENDING)
    if response not in {"accept", "reject"}:
        raise Http404("Response not found")
    connection.status = ResidentConnection.Status.ACCEPTED if response == "accept" else ResidentConnection.Status.REJECTED
    connection.save(update_fields=["status", "updated_at"])
    if response == "accept":
        Notification.objects.create(
            recipient=connection.sender,
            title="Connection accepted",
            message=f"{request.user.username} accepted your connection request.",
            link=reverse("direct_message_thread", kwargs={"pk": request.user.pk}),
        )
    else:
        Notification.objects.create(
            recipient=connection.sender,
            title="Connection request declined",
            message=f"{request.user.username} declined your connection request.",
            link=reverse("resident_directory"),
        )
    messages.success(request, "Connection accepted." if response == "accept" else "Connection request declined.")
    return redirect("resident_connections")


@estate_required
def direct_message_thread(request, pk):
    connection = ResidentConnection.objects.filter(
        estate=request.estate,
        status=ResidentConnection.Status.ACCEPTED,
    ).filter(
        Q(sender=request.user, recipient_id=pk) | Q(sender_id=pk, recipient=request.user)
    ).select_related("sender", "recipient").first()
    if not connection:
        raise Http404("Conversation not found")
    partner = connection.recipient if connection.sender_id == request.user.id else connection.sender
    request.session["active_message_partner_id"] = partner.pk
    messages_in_thread = DirectMessage.objects.filter(
        Q(sender=request.user, recipient=partner) | Q(sender=partner, recipient=request.user), estate=request.estate
    ).select_related("sender")
    DirectMessage.objects.filter(sender=partner, recipient=request.user, estate=request.estate, read_at__isnull=True).update(read_at=timezone.now())
    form = DirectMessageForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        if rate_limited(request, "direct-message", str(request.user.pk), limit=20, window_minutes=1):
            messages.error(request, "Too many messages. Please wait a minute.")
            return redirect("direct_message_thread", pk=partner.pk)
        message = form.save(commit=False)
        message.sender = request.user
        message.recipient = partner
        message.estate = request.estate
        message.save()
        Notification.objects.create(
            recipient=partner,
            title=f"New message from {request.user.username}",
            message=f"{request.user.username} sent you a private message.",
            link=reverse("direct_message_thread", kwargs={"pk": request.user.pk}),
        )
        if request.headers.get("X-Requested-With") == "XMLHttpRequest":
            return JsonResponse({"ok": True, "body": message.body, "created_at": message.created_at.strftime("%d %b, %H:%M")})
        return redirect(request.META.get("HTTP_REFERER") or "direct_message_thread", pk=partner.pk)
    referer = request.META.get("HTTP_REFERER")
    if referer and "/messages/" not in referer:
        return redirect(referer)
    return render(request, "complaints/direct_message_thread.html", {"open_message_drawer": True})
