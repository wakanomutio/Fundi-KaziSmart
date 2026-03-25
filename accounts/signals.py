from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import User, HomeownerProfile, ProviderProfile

@receiver(post_save, sender=User)
def create_profiles(sender, instance: User, created, **kwargs):
    if not created:
        return
    if instance.role == User.Role.HOMEOWNER:
        HomeownerProfile.objects.create(user=instance, full_name=instance.get_full_name() or instance.username)
    elif instance.role == User.Role.PROVIDER:
        ProviderProfile.objects.create(
            user=instance,
            display_name=instance.get_full_name() or instance.username,
            provider_type=ProviderProfile.ProviderType.TRACK_A,  # default; user can update
        )