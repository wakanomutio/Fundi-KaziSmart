from django.urls import path
from . import views



urlpatterns = [
    path("register/", views.register, name="register"),
    path("profile/edit/", views.edit_profile, name="edit_profile"),
    path("notifications/", views.notifications_page, name="notifications_page"),
    path("update-location/", views.update_fundi_location, name="update_fundi_location"),
    path("fundi-location/<int:provider_id>/", views.get_fundi_location, name="get_fundi_location"),
    path("track-fundi/<int:booking_id>/", views.track_fundi, name="track_fundi"),
]