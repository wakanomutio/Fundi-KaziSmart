from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse, HttpResponseForbidden
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.views.decorators.http import require_POST
from django.contrib import messages

from accounts.models import User, ProviderProfile
from .models import (
    Category,
    Booking,
    ProviderSkill,
    PortfolioItem,
    VerificationDocument,
    VerificationReview,
)
from .forms import VerificationDocumentForm, ProviderSkillForm, PortfolioItemForm
from audits.services import log_action
from audits.models import Notification
from messaging.models import MessageThread
from reviews.models import Review


def home(request):
    return render(request, "home.html")


@login_required
def providers_page(request):
    categories = Category.objects.all()
    return render(request, "providers.html", {"categories": categories})


def _haversine_km(lat1, lon1, lat2, lon2):
    from math import radians, sin, cos, sqrt, atan2

    R = 6371.0
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)

    a = (
        sin(dlat / 2) ** 2
        + cos(radians(lat1))
        * cos(radians(lat2))
        * sin(dlon / 2) ** 2
    )

    c = 2 * atan2(sqrt(a), sqrt(1 - a))
    return R * c


@login_required
def provider_search_api(request):
    category_id = request.GET.get("category_id")
    min_rating = float(request.GET.get("min_rating") or 0)
    lat = request.GET.get("lat")
    lng = request.GET.get("lng")

    qs = ProviderProfile.objects.filter(
        status=ProviderProfile.Status.VERIFIED,
        avg_rating__gte=min_rating
    )

    if category_id:
        qs = qs.filter(skills__category_id=category_id).distinct()

    results = []

    for p in qs:
        distance = None

        if lat and lng and p.base_latitude is not None and p.base_longitude is not None:
            distance = _haversine_km(
                float(lat),
                float(lng),
                p.base_latitude,
                p.base_longitude
            )

        results.append({
            "id": p.id,
            "name": p.display_name,
            "bio": p.bio[:160],
            "avg_rating": p.avg_rating,
            "rating_count": p.rating_count,
            "distance_km": distance,
            "profile_photo": p.profile_photo.url if p.profile_photo else None,
            "latitude": p.base_latitude,
            "longitude": p.base_longitude,
        })

    if lat and lng:
        results.sort(key=lambda x: (x["distance_km"] is None, x["distance_km"]))

    return JsonResponse({"providers": results})


@login_required
def create_booking(request):
    if request.user.role != User.Role.HOMEOWNER:
        return HttpResponseForbidden("Homeowners only")

    if request.method == "POST":
        provider_id = request.POST["provider_id"]
        category_id = request.POST.get("category_id")
        description = request.POST["description"]
        lat = request.POST.get("lat") or None
        lng = request.POST.get("lng") or None
        location_text = request.POST.get("location_text", "")

        provider = get_object_or_404(ProviderProfile, id=provider_id)
        homeowner = request.user.homeowner_profile

        booking = Booking.objects.create(
            homeowner=homeowner,
            provider=provider,
            category_id=category_id or None,
            description=description,
            service_latitude=float(lat) if lat else None,
            service_longitude=float(lng) if lng else None,
            service_location_text=location_text,
        )

        MessageThread.objects.create(
            booking=booking,
            homeowner=homeowner,
            provider=provider
        )

        log_action(booking, "CREATED", actor_user=request.user)

        Notification.objects.create(
            user=provider.user,
            title="New Booking Request",
            message=f"You have received a new booking request from {request.user.username}."
        )

    return redirect("providers_page")


@login_required
@require_POST
def accept_booking(request, booking_id):
    if request.user.role != User.Role.PROVIDER:
        return HttpResponseForbidden("Providers only")

    booking = get_object_or_404(
        Booking,
        id=booking_id,
        provider=request.user.provider_profile
    )

    booking.status = Booking.Status.ACCEPTED
    booking.save(update_fields=["status"])

    log_action(booking, "ACCEPTED", actor_user=request.user)

    Notification.objects.create(
        user=booking.homeowner.user,
        title="Booking Accepted",
        message=f"Your booking #{booking.id} was accepted by {booking.provider.display_name}."
    )

    return redirect("dashboard")


@login_required
@require_POST
def start_trip(request, booking_id):
    if request.user.role != User.Role.PROVIDER:
        return HttpResponseForbidden("Providers only")

    booking = get_object_or_404(
        Booking,
        id=booking_id,
        provider=request.user.provider_profile
    )

    booking.status = Booking.Status.ON_THE_WAY
    booking.save(update_fields=["status"])

    log_action(booking, "ON_THE_WAY", actor_user=request.user)

    Notification.objects.create(
        user=booking.homeowner.user,
        title="Fundi On The Way",
        message=f"{booking.provider.display_name} is on the way for booking #{booking.id}."
    )

    return redirect("dashboard")


@login_required
@require_POST
def mark_arrived(request, booking_id):
    if request.user.role != User.Role.PROVIDER:
        return HttpResponseForbidden("Providers only")

    booking = get_object_or_404(
        Booking,
        id=booking_id,
        provider=request.user.provider_profile
    )

    booking.status = Booking.Status.ARRIVED
    booking.save(update_fields=["status"])

    log_action(booking, "ARRIVED", actor_user=request.user)

    Notification.objects.create(
        user=booking.homeowner.user,
        title="Fundi Arrived",
        message=f"{booking.provider.display_name} has arrived for booking #{booking.id}."
    )

    return redirect("dashboard")


@login_required
@require_POST
def complete_booking(request, booking_id):
    if request.user.role != User.Role.PROVIDER:
        return HttpResponseForbidden("Providers only")

    booking = get_object_or_404(
        Booking,
        id=booking_id,
        provider=request.user.provider_profile
    )

    booking.status = Booking.Status.COMPLETED
    booking.save(update_fields=["status"])

    log_action(booking, "COMPLETED", actor_user=request.user)

    Notification.objects.create(
        user=booking.homeowner.user,
        title="Booking Completed",
        message=f"Booking #{booking.id} was completed by {booking.provider.display_name}."
    )

    return redirect("dashboard")


@login_required
@require_POST
def decline_booking(request, booking_id):
    if request.user.role != User.Role.PROVIDER:
        return HttpResponseForbidden("Providers only")

    booking = get_object_or_404(
        Booking,
        id=booking_id,
        provider=request.user.provider_profile
    )

    booking.status = Booking.Status.DECLINED
    booking.save(update_fields=["status"])

    log_action(booking, "DECLINED", actor_user=request.user)

    Notification.objects.create(
        user=booking.homeowner.user,
        title="Booking Declined",
        message=f"Your booking #{booking.id} was declined by {booking.provider.display_name}."
    )

    return redirect("dashboard")


@login_required
def dashboard(request):
    context = {"role": request.user.role}

    if request.user.role == User.Role.HOMEOWNER:
        bookings = Booking.objects.filter(
            homeowner=request.user.homeowner_profile
        ).select_related("provider", "category").order_by("-requested_at")

        context["bookings"] = bookings
        context["total_bookings"] = bookings.count()
        context["accepted_count"] = bookings.filter(status=Booking.Status.ACCEPTED).count()
        context["completed_count"] = bookings.filter(status=Booking.Status.COMPLETED).count()

    elif request.user.role == User.Role.PROVIDER:
        bookings = Booking.objects.filter(
            provider=request.user.provider_profile
        ).select_related("homeowner", "category").order_by("-requested_at")

        context["bookings"] = bookings
        context["total_bookings"] = bookings.count()
        context["pending_count"] = bookings.filter(status=Booking.Status.REQUESTED).count()
        context["completed_count"] = bookings.filter(status=Booking.Status.COMPLETED).count()

    elif request.user.role == User.Role.ADMIN:
        context["total_users"] = User.objects.count()
        context["total_homeowners"] = User.objects.filter(role=User.Role.HOMEOWNER).count()
        context["total_providers"] = User.objects.filter(role=User.Role.PROVIDER).count()

        context["verified_providers"] = ProviderProfile.objects.filter(
            status=ProviderProfile.Status.VERIFIED
        ).count()

        context["pending_providers"] = ProviderProfile.objects.filter(
            status=ProviderProfile.Status.PENDING
        ).count()

        context["rejected_providers"] = ProviderProfile.objects.filter(
            status=ProviderProfile.Status.REJECTED
        ).count()

        context["total_bookings"] = Booking.objects.count()
        context["pending_bookings"] = Booking.objects.filter(status=Booking.Status.REQUESTED).count()
        context["accepted_bookings"] = Booking.objects.filter(status=Booking.Status.ACCEPTED).count()
        context["completed_bookings"] = Booking.objects.filter(status=Booking.Status.COMPLETED).count()
        context["declined_bookings"] = Booking.objects.filter(status=Booking.Status.DECLINED).count()

        context["booking_chart_labels"] = ["Pending", "Accepted", "Completed", "Declined"]
        context["booking_chart_data"] = [
            context["pending_bookings"],
            context["accepted_bookings"],
            context["completed_bookings"],
            context["declined_bookings"],
        ]

        context["provider_chart_labels"] = ["Verified", "Pending", "Rejected"]
        context["provider_chart_data"] = [
            context["verified_providers"],
            context["pending_providers"],
            context["rejected_providers"],
        ]

        context["recent_bookings"] = Booking.objects.select_related(
            "homeowner", "provider", "category"
        ).order_by("-requested_at")[:5]

        context["recent_reviews"] = Review.objects.select_related(
            "homeowner", "provider"
        ).order_by("-created_at")[:5]

        context["recent_verifications"] = VerificationReview.objects.select_related(
            "provider", "admin_user"
        ).order_by("-reviewed_at")[:5]

        # All users
        context["all_users"] = User.objects.order_by("-date_joined")

        # All verification history
        context["verification_history"] = VerificationReview.objects.select_related(
            "provider", "admin_user"
        ).order_by("-reviewed_at")

        # All providers
        context["all_providers"] = ProviderProfile.objects.select_related("user").order_by("display_name")

    return render(request, "dashboard/dashboard.html", context)


@staff_member_required
def admin_verification_list(request):
    providers = ProviderProfile.objects.filter(
        status=ProviderProfile.Status.PENDING
    ).order_by("-updated_at")

    return render(request, "dashboard/admin_verification_list.html", {
        "providers": providers
    })


@staff_member_required
def admin_verify_provider(request, provider_id):
    provider = get_object_or_404(ProviderProfile, id=provider_id)
    documents = provider.documents.all().order_by("-uploaded_at")

    if request.method == "POST":
        decision = request.POST.get("decision")
        notes = request.POST.get("notes", "").strip()

        if decision == "APPROVED":
            provider.status = ProviderProfile.Status.VERIFIED
        elif decision == "REJECTED":
            provider.status = ProviderProfile.Status.REJECTED
        else:
            return HttpResponseForbidden("Invalid decision.")

        provider.save(update_fields=["status"])

        VerificationReview.objects.create(
            provider=provider,
            admin_user=request.user,
            decision=decision,
            notes=notes
        )

        Notification.objects.create(
            user=provider.user,
            title="Verification Update",
            message=f"Your provider verification was {decision.lower()}."
        )

        if decision == "APPROVED":
            messages.success(
                request,
                f"{provider.display_name} has been verified successfully."
            )
        else:
            messages.success(
                request,
                f"{provider.display_name} has been rejected successfully."
            )

        return redirect("admin_verification_list")

    return render(request, "dashboard/admin_verify_provider.html", {
        "provider": provider,
        "documents": documents
    })


@login_required
def upload_verification_document(request):
    if request.user.role != User.Role.PROVIDER:
        return HttpResponseForbidden("Providers only.")

    provider = request.user.provider_profile

    if request.method == "POST":
        form = VerificationDocumentForm(request.POST, request.FILES)

        if form.is_valid():
            document = form.save(commit=False)
            document.provider = provider
            document.save()

            return redirect("upload_verification_document")
    else:
        form = VerificationDocumentForm()

    documents = provider.documents.all().order_by("-uploaded_at")

    return render(request, "marketplace/upload_verification_document.html", {
        "form": form,
        "documents": documents,
        "provider": provider,
    })


@login_required
def upload_portfolio_item(request):
    if request.user.role != User.Role.PROVIDER:
        return HttpResponseForbidden("Providers only.")

    provider = request.user.provider_profile

    if request.method == "POST":
        form = PortfolioItemForm(request.POST, request.FILES)

        if form.is_valid():
            item = form.save(commit=False)
            item.provider = provider
            item.save()

            return redirect("upload_portfolio_item")
    else:
        form = PortfolioItemForm()

    portfolio_items = provider.portfolio.all().order_by("-uploaded_at")

    return render(request, "marketplace/upload_portfolio_item.html", {
        "form": form,
        "portfolio_items": portfolio_items,
        "provider": provider,
    })


def provider_profile(request, provider_id):
    provider = get_object_or_404(
        ProviderProfile.objects.prefetch_related(
            "skills__category",
            "portfolio"
        ),
        id=provider_id,
        status=ProviderProfile.Status.VERIFIED
    )

    category_id = request.GET.get("category_id")
    selected_category_name = None

    if category_id:
        category = Category.objects.filter(id=category_id).first()
        if category:
            selected_category_name = category.name

    reviews = Review.objects.filter(provider=provider).order_by("-created_at")[:10]

    completed_jobs = Booking.objects.filter(
        provider=provider,
        status=Booking.Status.COMPLETED
    ).select_related("category").order_by("-requested_at")

    return render(request, "marketplace/provider_profile.html", {
        "provider": provider,
        "reviews": reviews,
        "skills": provider.skills.all(),
        "portfolio_items": provider.portfolio.all().order_by("-uploaded_at"),
        "completed_jobs": completed_jobs,
        "category_id": category_id,
        "selected_category_name": selected_category_name,
    })


@login_required
def manage_provider_skills(request):
    if request.user.role != User.Role.PROVIDER:
        return HttpResponseForbidden("Providers only.")

    provider = request.user.provider_profile

    if request.method == "POST":
        form = ProviderSkillForm(request.POST)

        if form.is_valid():
            skill = form.save(commit=False)
            skill.provider = provider

            exists = ProviderSkill.objects.filter(
                provider=provider,
                category=skill.category
            ).exists()

            if not exists:
                skill.save()

            return redirect("manage_provider_skills")
    else:
        form = ProviderSkillForm()

    skills = provider.skills.select_related("category").all().order_by("category__name")

    return render(request, "marketplace/manage_provider_skills.html", {
        "form": form,
        "skills": skills,
        "provider": provider,
    })


@login_required
@require_POST
def delete_provider_skill(request, skill_id):
    if request.user.role != User.Role.PROVIDER:
        return HttpResponseForbidden("Providers only.")

    skill = get_object_or_404(
        ProviderSkill,
        id=skill_id,
        provider=request.user.provider_profile
    )

    skill.delete()
    return redirect("manage_provider_skills")


@login_required
def book_provider(request, provider_id):
    if request.user.role != User.Role.HOMEOWNER:
        return HttpResponseForbidden("Homeowners only.")

    provider = get_object_or_404(
        ProviderProfile,
        id=provider_id,
        status=ProviderProfile.Status.VERIFIED
    )

    category_id = request.GET.get("category_id") or request.POST.get("category_id")
    selected_category_name = None

    if category_id:
        category = Category.objects.filter(id=category_id).first()

        if category:
            selected_category_name = category.name

    if request.method == "POST":

        category_id = request.POST.get("category_id")

        if not category_id:
            messages.error(request, "Please select a service category before booking.")

            return render(request, "marketplace/book_provider.html", {
                "provider": provider,
                "category_id": None,
                "selected_category_name": None,
            })

        description = request.POST.get("description")
        lat = request.POST.get("lat") or None
        lng = request.POST.get("lng") or None
        location_text = request.POST.get("location_text", "")

        booking = Booking.objects.create(
            homeowner=request.user.homeowner_profile,
            provider=provider,
            category_id=int(category_id),
            description=description,
            service_latitude=float(lat) if lat else None,
            service_longitude=float(lng) if lng else None,
            service_location_text=location_text,
        )

        MessageThread.objects.create(
            booking=booking,
            homeowner=request.user.homeowner_profile,
            provider=provider
        )

        log_action(booking, "CREATED", actor_user=request.user)

        Notification.objects.create(
            user=provider.user,
            title="New Booking Request",
            message=f"You have received a new booking request from {request.user.username}."
        )

        return redirect("dashboard")

    return render(request, "marketplace/book_provider.html", {
        "provider": provider,
        "category_id": category_id,
        "selected_category_name": selected_category_name,
    })


@login_required
def role_home(request):
    if request.user.role == User.Role.HOMEOWNER:
        return redirect("providers_page")

    elif request.user.role == User.Role.PROVIDER:
        return redirect("dashboard")

    elif request.user.role == User.Role.ADMIN:
        return redirect("dashboard")

    return redirect("home")


@login_required
@require_POST
def delete_verification_document(request, doc_id):
    if request.user.role != User.Role.PROVIDER:
        return HttpResponseForbidden("Providers only.")

    document = get_object_or_404(
        VerificationDocument,
        id=doc_id,
        provider=request.user.provider_profile
    )

    document.delete()
    return redirect("upload_verification_document")


@login_required
@require_POST
def delete_portfolio_item(request, item_id):
    if request.user.role != User.Role.PROVIDER:
        return HttpResponseForbidden("Providers only.")

    item = get_object_or_404(
        PortfolioItem,
        id=item_id,
        provider=request.user.provider_profile
    )

    item.delete()
    return redirect("upload_portfolio_item")