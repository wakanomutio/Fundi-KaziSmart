from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponseForbidden
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count

from accounts.models import User, ProviderProfile
from marketplace.models import Booking
from .models import Review
from .forms import ReviewForm


@login_required
def create_review(request, booking_id):
    if request.user.role != User.Role.HOMEOWNER:
        return HttpResponseForbidden("Homeowners only.")

    booking = get_object_or_404(
        Booking,
        id=booking_id,
        homeowner=request.user.homeowner_profile
    )

    if hasattr(booking, "review"):
        return HttpResponseForbidden("This booking has already been reviewed.")

    if booking.status != Booking.Status.COMPLETED:
        return HttpResponseForbidden("Only completed bookings can be reviewed.")

    if request.method == "POST":
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.booking = booking
            review.homeowner = booking.homeowner
            review.provider = booking.provider
            review.save()

            provider = booking.provider
            stats = provider.reviews_received.aggregate(
                avg=Avg("rating"),
                count=Count("id")
            )

            provider.avg_rating = stats["avg"] or 0
            provider.rating_count = stats["count"] or 0
            provider.save(update_fields=["avg_rating", "rating_count"])

            return redirect("provider_reviews", provider_id=provider.id)
    else:
        form = ReviewForm()

    return render(request, "reviews/create_review.html", {
        "form": form,
        "booking": booking,
    })


def provider_reviews(request, provider_id):
    provider = get_object_or_404(ProviderProfile, id=provider_id)
    reviews = Review.objects.filter(provider=provider).order_by("-created_at")

    return render(request, "reviews/provider_reviews.html", {
        "provider": provider,
        "reviews": reviews,
    })