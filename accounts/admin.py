from django.contrib import admin
from .models import User, HomeownerProfile, ProviderProfile

admin.site.register(User)
admin.site.register(HomeownerProfile)
admin.site.register(ProviderProfile)