from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("providers/", views.providers_page, name="providers_page"),
    path("api/providers/search/", views.provider_search_api, name="provider_search_api"),
    path("booking/create/", views.create_booking, name="create_booking"),
    path("booking/<int:booking_id>/accept/", views.accept_booking, name="accept_booking"),
    path("booking/<int:booking_id>/decline/", views.decline_booking, name="decline_booking"),
]