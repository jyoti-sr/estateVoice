from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model
from django.db.models import Q
from .models import Complaint, CommunityComment, CommunityIssue, DirectMessage, Estate, ResidentProfile, Status


class ResidentRegistrationForm(UserCreationForm):
    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150)
    email = forms.EmailField()
    house_lane = forms.ChoiceField(
        choices=ResidentProfile.HouseLane.choices,
        label="House lane",
    )
    house_number = forms.IntegerField(
        min_value=1,
        label="House number",
        widget=forms.NumberInput(attrs={"min": 1, "step": 1}),
    )

    class Meta(UserCreationForm.Meta):
        fields = ("first_name", "last_name", "house_lane", "house_number", "email", "username", "password1", "password2")

    field_order = ("first_name", "last_name", "house_lane", "house_number", "email", "username", "password1", "password2")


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
        fields = ("title", "area", "summary", "image", "show_author")
        labels = {
            "title": "Issue title",
            "area": "Shared area or location",
            "summary": "What needs attention?",
            "show_author": "Show my name with this community post",
        }
        widgets = {
            "summary": forms.Textarea(attrs={"rows": 6, "placeholder": "Describe a general estate issue. Do not include names, apartment numbers, or allegations."}),
            "image": forms.ClearableFileInput(attrs={"accept": "image/*"}),
        }


class StaffCaseUpdateForm(forms.Form):
    status = forms.ChoiceField(choices=Status.choices)
    assigned_to = forms.ModelChoiceField(queryset=get_user_model().objects.none(), required=False, empty_label="Unassigned")
    message = forms.CharField(required=False, widget=forms.Textarea(attrs={"rows": 4, "placeholder": "Write an update visible to the resident."}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["assigned_to"].queryset = get_user_model().objects.filter(
            Q(groups__name="Management") | Q(groups__name="DGM") | Q(is_staff=True)
        ).distinct().order_by("username")


class StaffCommunityIssueUpdateForm(forms.Form):
    status = forms.ChoiceField(choices=Status.choices)
    message = forms.CharField(required=False, widget=forms.Textarea(attrs={"rows": 4, "placeholder": "Write an update visible to every resident."}))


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
