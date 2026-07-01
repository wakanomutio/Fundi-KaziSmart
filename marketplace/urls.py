from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("providers/", views.providers_page, name="providers_page"),
    path("api/providers/search/", views.provider_search_api, name="provider_search_api"),
    path("booking/create/", views.create_booking, name="create_booking"),
    path("booking/<int:booking_id>/accept/", views.accept_booking, name="accept_booking"),
    path("booking/<int:booking_id>/decline/", views.decline_booking, name="decline_booking"),
    path("booking/<int:booking_id>/start-trip/", views.start_trip, name="start_trip"),
    path("booking/<int:booking_id>/arrived/", views.mark_arrived, name="mark_arrived"),
    path("booking/<int:booking_id>/complete/", views.complete_booking, name="complete_booking"),
]