from django.contrib import admin
from .models import Complaint, ComplaintUpdate, CommunityComment, CommunityIssue, CommunityIssueUpdate, CommunityReaction, CommunityReport, DirectMessage, Estate, EstateMembership, ResidentConnection


@admin.register(Estate)
class EstateAdmin(admin.ModelAdmin):
    list_display = ("name", "created_at")


@admin.register(EstateMembership)
class EstateMembershipAdmin(admin.ModelAdmin):
    list_display = ("user", "estate", "role", "status", "created_at")
    list_filter = ("estate", "role", "status")
    actions = ["approve_membership_requests", "approve_director_requests"]

    @admin.action(description="Approve selected Resident/Management requests")
    def approve_membership_requests(self, request, queryset):
        queryset.filter(
            role__in=[EstateMembership.Role.RESIDENT, EstateMembership.Role.MANAGEMENT],
            status=EstateMembership.Status.PENDING,
        ).update(status=EstateMembership.Status.APPROVED)

    @admin.action(description="Approve selected Director access requests")
    def approve_director_requests(self, request, queryset):
        queryset.filter(role=EstateMembership.Role.DIRECTOR, status=EstateMembership.Status.PENDING).update(status=EstateMembership.Status.APPROVED)


class ComplaintUpdateInline(admin.TabularInline):
    model = ComplaintUpdate
    extra = 1


class CommunityIssueUpdateInline(admin.TabularInline):
    model = CommunityIssueUpdate
    extra = 0


@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    list_display = ("reference", "category", "status", "raised_by", "assigned_to", "updated_at")
    list_filter = ("status", "category")
    search_fields = ("reference", "location", "description")
    inlines = [ComplaintUpdateInline]


@admin.register(CommunityIssue)
class CommunityIssueAdmin(admin.ModelAdmin):
    list_display = ("title", "raised_by", "show_author", "area", "status", "published", "updated_at")
    list_filter = ("published", "status")
    inlines = [CommunityIssueUpdateInline]


@admin.register(CommunityComment)
class CommunityCommentAdmin(admin.ModelAdmin):
    list_display = ("issue", "author", "is_approved", "created_at")
    list_filter = ("is_approved",)


@admin.register(CommunityReaction)
class CommunityReactionAdmin(admin.ModelAdmin):
    list_display = ("issue", "user", "kind", "updated_at")


@admin.register(CommunityReport)
class CommunityReportAdmin(admin.ModelAdmin):
    list_display = ("issue", "reported_by", "created_at")


@admin.register(ResidentConnection)
class ResidentConnectionAdmin(admin.ModelAdmin):
    list_display = ("sender", "recipient", "status", "created_at")
    list_filter = ("status",)


@admin.register(DirectMessage)
class DirectMessageAdmin(admin.ModelAdmin):
    list_display = ("sender", "recipient", "created_at", "read_at")
    search_fields = ("sender__username", "recipient__username", "body")
