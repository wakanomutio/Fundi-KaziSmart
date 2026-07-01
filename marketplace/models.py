from django.db import models
from accounts.models import HomeownerProfile, ProviderProfile, User

class Category(models.Model):
    name = models.CharField(max_length=120, unique=True)
    def __str__(self): return self.name

class ProviderSkill(models.Model):
    provider = models.ForeignKey(ProviderProfile, on_delete=models.CASCADE, related_name="skills")
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    skill_notes = models.CharField(max_length=255, blank=True)

    class Meta:
        unique_together = ("provider", "category")

    def __str__(self):
        return f"{self.provider.display_name} - {self.category.name}"
    
class VerificationDocument(models.Model):
    class DocType(models.TextChoices):
        NATIONAL_ID = "NATIONAL_ID", "National ID"
        TRADE_CERT = "TRADE_CERT", "Trade Certificate"
        TRANSCRIPT = "TRANSCRIPT", "Transcript"
        CERTIFICATE = "CERTIFICATE", "Certificate"
        RECOMMENDATION = "RECOMMENDATION", "Recommendation"

    provider = models.ForeignKey(ProviderProfile, on_delete=models.CASCADE, related_name="documents")
    doc_type = models.CharField(max_length=30, choices=DocType.choices)
    file = models.FileField(upload_to="verification_docs/")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.provider.display_name} - {self.doc_type}"

class PortfolioItem(models.Model):
    class MediaType(models.TextChoices):
        PHOTO = "PHOTO", "Photo"
        VIDEO = "VIDEO", "Video"

    provider = models.ForeignKey(ProviderProfile, on_delete=models.CASCADE, related_name="portfolio")
    media_type = models.CharField(max_length=10, choices=MediaType.choices)
    media = models.FileField(upload_to="portfolio/")
    caption = models.CharField(max_length=255, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.provider.display_name} - {self.media_type}"

class VerificationReview(models.Model):
    class Decision(models.TextChoices):
        APPROVED = "APPROVED", "Approved"
        REJECTED = "REJECTED", "Rejected"

    provider = models.ForeignKey(ProviderProfile, on_delete=models.CASCADE, related_name="reviews_admin")
    admin_user = models.ForeignKey(User, on_delete=models.CASCADE)
    decision = models.CharField(max_length=20, choices=Decision.choices)
    notes = models.TextField(blank=True)
    reviewed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.provider.display_name} - {self.decision}"

class Booking(models.Model):
    class Status(models.TextChoices):
        REQUESTED = "REQUESTED", "Requested"
        ACCEPTED = "ACCEPTED", "Accepted"
        ON_THE_WAY = "ON_THE_WAY", "On the Way"
        ARRIVED = "ARRIVED", "Arrived"
        DECLINED = "DECLINED", "Declined"
        COMPLETED = "COMPLETED", "Completed"
        CANCELLED = "CANCELLED", "Cancelled"

    homeowner = models.ForeignKey(HomeownerProfile, on_delete=models.CASCADE, related_name="bookings")
    provider = models.ForeignKey(ProviderProfile, on_delete=models.CASCADE, related_name="bookings")
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.REQUESTED)

    requested_at = models.DateTimeField(auto_now_add=True)
    scheduled_for = models.DateTimeField(null=True, blank=True)

    service_location_text = models.CharField(max_length=255, blank=True)
    service_latitude = models.FloatField(null=True, blank=True)
    service_longitude = models.FloatField(null=True, blank=True)

    def __str__(self):
        return f"Booking #{self.id} - {self.status}"