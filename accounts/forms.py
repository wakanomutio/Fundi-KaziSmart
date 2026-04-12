from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, HomeownerProfile, ProviderProfile


class RegisterForm(UserCreationForm):
    username = forms.CharField(label="Preferred Username")
    full_name = forms.CharField(max_length=120)

    role = forms.ChoiceField(
    choices=[
        (User.Role.HOMEOWNER, "Homeowner"),
        (User.Role.PROVIDER, "Provider"),
    ]
)

    phone_optional = forms.CharField(required=False)

    address_text = forms.CharField(required=False)

    bio = forms.CharField(
        widget=forms.Textarea(attrs={"rows": 4}),
        required=False
    )

    provider_type = forms.ChoiceField(
        choices=[
            ("", "---------"),
            ("TRACK_A", "Track A (Experienced)"),
            ("TRACK_B", "Track B (Graduate/Self-taught)")
        ],
        required=False
    )

    class Meta:
        model = User
        fields = [
            "username",
            "email",
            "full_name",
            "role",
            "phone_optional",
            "address_text",
            "bio",
            "provider_type",
            "password1",
            "password2",
        ]

    def clean(self):
        cleaned_data = super().clean()
        role = cleaned_data.get("role")
        provider_type = cleaned_data.get("provider_type")

        if role == "PROVIDER" and not provider_type:
            self.add_error("provider_type", "Please select a provider type.")

        return cleaned_data


class HomeownerProfileForm(forms.ModelForm):
    class Meta:
        model = HomeownerProfile
        fields = ["full_name", "phone_optional", "address_text", "latitude", "longitude"]


class ProviderProfileForm(forms.ModelForm):
    class Meta:
        model = ProviderProfile
        fields = ["display_name", "provider_type", "bio", "profile_photo", "base_latitude", "base_longitude"]