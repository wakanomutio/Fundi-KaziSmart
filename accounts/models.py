from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    class Role(models.TextChoices):
        HOMEOWNER = "HOMEOWNER", "Homeowner"
        PROVIDER = "PROVIDER", "Service Provider"
        ADMIN = "ADMIN", "Admin"

    role = models.CharField(max_length=20, choices=Role.choices, default=Role.HOMEOWNER)

class HomeownerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="homeowner_profile")
    full_name = models.CharField(max_length=120)
    phone_optional = models.CharField(max_length=30, blank=True)
    address_text = models.CharField(max_length=255, blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.full_name

class ProviderProfile(models.Model):
    class ProviderType(models.TextChoices):
        TRACK_A = "TRACK_A", "Track A (Experienced)"
        TRACK_B = "TRACK_B", "Track B (Graduate/Self-taught)"

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        VERIFIED = "VERIFIED", "Verified"
        REJECTED = "REJECTED", "Rejected"

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="provider_profile")
    display_name = models.CharField(max_length=120)
    provider_type = models.CharField(max_length=20, choices=ProviderType.choices)
    bio = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)

    profile_photo = models.ImageField(upload_to="provider_photos/", blank=True, null=True)

    base_latitude = models.FloatField(null=True, blank=True)
    base_longitude = models.FloatField(null=True, blank=True)

    avg_rating = models.FloatField(default=0)
    rating_count = models.IntegerField(default=0)

    updated_at = models.DateTimeField(auto_now=True)

    current_latitude = models.FloatField(null=True, blank=True)
    current_longitude = models.FloatField(null=True, blank=True)
    last_location_update = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.display_name