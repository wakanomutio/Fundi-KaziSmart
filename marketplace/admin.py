from django.contrib import admin
from .models import (
    Category,
    ProviderSkill,
    VerificationDocument,
    PortfolioItem,
    VerificationReview,
    Booking,
)

admin.site.register(Category)
admin.site.register(ProviderSkill)
admin.site.register(VerificationDocument)
admin.site.register(PortfolioItem)
admin.site.register(VerificationReview)
admin.site.register(Booking)