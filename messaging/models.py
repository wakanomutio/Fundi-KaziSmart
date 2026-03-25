from django.db import models
from django.conf import settings
from marketplace.models import Booking
from accounts.models import HomeownerProfile, ProviderProfile

class MessageThread(models.Model):
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name="thread")
    homeowner = models.ForeignKey(HomeownerProfile, on_delete=models.CASCADE)
    provider = models.ForeignKey(ProviderProfile, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Thread for Booking #{self.booking.id}"

class Message(models.Model):
    thread = models.ForeignKey(MessageThread, on_delete=models.CASCADE, related_name="messages")
    sender_user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    body = models.TextField()
    sent_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.sender_user.username}: {self.body[:30]}"