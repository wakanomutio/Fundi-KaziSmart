from django.urls import path
from . import views

urlpatterns = [
    # Create a review for a completed booking
    path("create/<int:booking_id>/", views.create_review, name="create_review"),

    # View all reviews for a provider
    path("provider/<int:provider_id>/", views.provider_reviews, name="provider_reviews"),
]