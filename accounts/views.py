from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden

from .forms import RegisterForm, HomeownerProfileForm, ProviderProfileForm


@login_required
def edit_profile(request):
    if request.user.role == "HOMEOWNER":
        profile = request.user.homeowner_profile
        FormClass = HomeownerProfileForm
    elif request.user.role == "PROVIDER":
        profile = request.user.provider_profile
        FormClass = ProviderProfileForm
    else:
        return HttpResponseForbidden("Unsupported role.")

    if request.method == "POST":
        form = FormClass(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            return redirect("dashboard")
    else:
        form = FormClass(instance=profile)

    return render(request, "accounts/edit_profile.html", {"form": form})


def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)

            # Only allow safe public roles from registration
            selected_role = form.cleaned_data["role"]
            if selected_role not in ["HOMEOWNER", "PROVIDER"]:
                selected_role = "HOMEOWNER"

            user.role = selected_role
            user.email = form.cleaned_data["email"]

            full_name = form.cleaned_data["full_name"].strip()

            if " " in full_name:
                first_name, last_name = full_name.split(" ", 1)
            else:
                first_name = full_name
                last_name = ""

            user.first_name = first_name
            user.last_name = last_name
            user.save()

            if user.role == "HOMEOWNER":
                homeowner_profile = user.homeowner_profile
                homeowner_profile.full_name = full_name
                homeowner_profile.phone_optional = form.cleaned_data.get("phone_optional", "")
                homeowner_profile.address_text = form.cleaned_data.get("address_text", "")
                homeowner_profile.save()

            elif user.role == "PROVIDER":
                provider_profile = user.provider_profile
                provider_profile.display_name = full_name
                provider_profile.provider_type = form.cleaned_data["provider_type"]
                provider_profile.bio = form.cleaned_data.get("bio", "")
                provider_profile.save()

            login(request, user)
            return redirect("home")
    else:
        form = RegisterForm()

    return render(request, "accounts/register.html", {"form": form})


@login_required
def notifications_page(request):
    notifications = request.user.notifications.all().order_by("-created_at")
    request.user.notifications.filter(is_read=False).update(is_read=True)

    return render(request, "accounts/notifications.html", {
        "notifications": notifications
    })