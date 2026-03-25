from django.urls import path
from . import views



urlpatterns = [
    path("register/", views.register, name="register"),
    path("profile/edit/", views.edit_profile, name="edit_profile"),
    path("notifications/", views.notifications_page, name="notifications_page"),
]