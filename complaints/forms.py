from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth import get_user_model
from django.db.models import Q
from .estate_addresses import LANE_CHOICES, LANE_NUMBERS
from .models import Complaint, CommunityComment, CommunityIssue, DirectMessage, Estate, EstateMembership, ResidentProfile, Status


class ResidentRegistrationForm(UserCreationForm):
    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150)
    email = forms.EmailField()
    requested_role = forms.ChoiceField(choices=EstateMembership.Role.choices, label="Role requested")
    consent = forms.BooleanField(label="I have read and agree to the Applicant Data Consent.", required=True)
    house_lane = forms.ChoiceField(choices=LANE_CHOICES, label="House lane")
    house_number = forms.ChoiceField(choices=(), label="House number")

    class Meta(UserCreationForm.Meta):
        fields = ("first_name", "last_name", "house_lane", "house_number", "email", "username", "password1", "password2")

    field_order = ("first_name", "last_name", "house_lane", "house_number", "email", "requested_role", "username", "password1", "password2", "consent")

    def clean_email(self):
        return self.cleaned_data["email"].strip().lower()

    def clean_username(self):
        username = self.cleaned_data["username"].strip().lower()
        if get_user_model().objects.filter(username__iexact=username).exists():
            raise forms.ValidationError("This username is already in use.")
        return username

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        lane = self.data.get("house_lane") or self.initial.get("house_lane")
        numbers = LANE_NUMBERS.get(lane, (None, ()))[1]
        self.fields["house_number"].choices = [(number, number) for number in numbers]

    def clean(self):
        cleaned_data = super().clean()
        lane = cleaned_data.get("house_lane")
        house_number = cleaned_data.get("house_number")
        allowed_numbers = LANE_NUMBERS.get(lane, (None, ()))[1]
        if lane and house_number and house_number not in allowed_numbers:
            self.add_error("house_number", "Choose a valid house number for the selected house lane.")
        elif lane and house_number and ResidentProfile.objects.filter(
            house_lane=lane,
            house_number=house_number,
        ).exists():
            self.add_error("house_number", "An account is already registered for this house address.")
        return cleaned_data


class CaseInsensitiveAuthenticationForm(AuthenticationForm):
    def clean_username(self):
        username = self.cleaned_data["username"].strip()
        user = get_user_model().objects.filter(username__iexact=username).only("username").first()
        return user.username if user else username.lower()


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = get_user_model()
        fields = ("first_name", "last_name", "email", "username")

    def clean_username(self):
        username = self.cleaned_data["username"].strip().lower()
        if get_user_model().objects.filter(username__iexact=username).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("This username is already in use.")
        return username

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if get_user_model().objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("An account already exists for this email address.")
        return email


class ResidentProfileForm(forms.ModelForm):
    class Meta:
        model = ResidentProfile
        fields = ("house_lane", "house_number")
        labels = {"house_lane": "House lane", "house_number": "House number"}


class ComplaintForm(forms.ModelForm):
    class Meta:
        model = Complaint
        fields = ("category", "location", "description")
        widgets = {"description": forms.Textarea(attrs={"rows": 6, "placeholder": "Describe the issue. Do not include another resident's personal information unless essential."})}


class CommentForm(forms.ModelForm):
    class Meta:
        model = CommunityComment
        fields = ("message",)
        widgets = {"message": forms.Textarea(attrs={"rows": 3, "placeholder": "Keep comments factual. Do not name individuals or post personal details."})}


class CommunityIssueForm(forms.ModelForm):
    class Meta:
        model = CommunityIssue
        fields = ("title", "area", "summary", "show_author")
        labels = {
            "title": "Issue title",
            "area": "Shared area or location",
            "summary": "What needs attention?",
            "show_author": "Show my name with this community post",
        }
        widgets = {
            "summary": forms.Textarea(attrs={"rows": 6, "placeholder": "Describe a general estate issue. Do not include names, apartment numbers, or allegations."}),
        }


class StaffCaseUpdateForm(forms.Form):
    status = forms.ChoiceField(choices=[
        (Status.SUBMITTED, "Open"),
        (Status.IN_PROGRESS, "In progress"),
        (Status.RESOLVED, "Resolved"),
        (Status.CLOSED, "Closed"),
    ])
    assigned_to = forms.ModelChoiceField(queryset=get_user_model().objects.none(), required=False, empty_label="Unassigned")
    assigned_to_service = forms.ChoiceField(choices=[("", "No service"), ("APCOA Ireland", "APCOA Ireland"), ("Landscaper", "Landscaper")], required=False)
    message = forms.CharField(required=True, widget=forms.Textarea(attrs={"rows": 4, "placeholder": "Write a required update visible to the resident."}))

    def __init__(self, *args, **kwargs):
        estate = kwargs.pop("estate", None)
        super().__init__(*args, **kwargs)
        if estate:
            self.fields["assigned_to"].queryset = get_user_model().objects.filter(
                estate_memberships__estate=estate,
                estate_memberships__status="approved",
                estate_memberships__role=EstateMembership.Role.DIRECTOR,
            ).distinct().order_by("username")


class StaffCommunityIssueUpdateForm(forms.Form):
    status = forms.ChoiceField(choices=[
        (Status.SUBMITTED, "Open"),
        (Status.IN_PROGRESS, "In progress"),
        (Status.RESOLVED, "Resolved"),
        (Status.CLOSED, "Closed"),
    ])
    assigned_to = forms.ModelChoiceField(queryset=get_user_model().objects.none(), required=False, empty_label="Unassigned")
    assigned_to_service = forms.ChoiceField(choices=[("", "No service"), ("APCOA Ireland", "APCOA Ireland"), ("Landscaper", "Landscaper")], required=False)
    message = forms.CharField(required=True, widget=forms.Textarea(attrs={"rows": 4, "placeholder": "Write a required update visible to every resident."}))

    def __init__(self, *args, **kwargs):
        estate = kwargs.pop("estate", None)
        super().__init__(*args, **kwargs)
        if estate:
            self.fields["assigned_to"].queryset = get_user_model().objects.filter(
                estate_memberships__estate=estate, estate_memberships__status="approved",
                estate_memberships__role=EstateMembership.Role.DIRECTOR,
            ).distinct().order_by("username")


class DirectMessageForm(forms.ModelForm):
    class Meta:
        model = DirectMessage
        fields = ("body",)
        widgets = {"body": forms.Textarea(attrs={"rows": 3, "placeholder": "Write a message…"})}


class EstateForm(forms.ModelForm):
    class Meta:
        model = Estate
        fields = ("name", "description")
        widgets = {"description": forms.Textarea(attrs={"rows": 3, "placeholder": "Short description of the estate."})}


class PasswordResetRequestForm(forms.Form):
    email = forms.EmailField(label="Email address")

    def clean_email(self):
        return self.cleaned_data["email"].strip().lower()


class RegistrationEmailRequestForm(forms.Form):
    email = forms.EmailField(label="Email address")

    def clean_email(self):
        return self.cleaned_data["email"].strip().lower()


class PasswordResetOTPForm(forms.Form):
    code = forms.CharField(label="Verification code", min_length=6, max_length=6)

    def clean_code(self):
        code = self.cleaned_data["code"]
        if not code.isdigit():
            raise forms.ValidationError("Enter the 6-digit code from your email.")
        return code


class PasswordResetConfirmForm(forms.Form):
    new_password1 = forms.CharField(label="New password", widget=forms.PasswordInput)
    new_password2 = forms.CharField(label="Confirm new password", widget=forms.PasswordInput)

    def clean(self):
        cleaned_data = super().clean()
        if cleaned_data.get("new_password1") != cleaned_data.get("new_password2"):
            self.add_error("new_password2", "The passwords do not match.")
        return cleaned_data
