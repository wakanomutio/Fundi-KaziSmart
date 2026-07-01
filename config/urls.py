from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from marketplace import views

urlpatterns = [
    path("", views.home, name="home"),
    path("home-redirect/", views.role_home, name="role_home"),
    path("dashboard/", views.dashboard, name="dashboard"),

    path("admin/verifications/", views.admin_verification_list, name="admin_verification_list"),
    path("admin/verifications/<int:provider_id>/", views.admin_verify_provider, name="admin_verify_provider"),

    path("admin/", admin.site.urls),

    path("accounts/", include("accounts.urls")),
    path("accounts/", include("django.contrib.auth.urls")),

    path("providers/", views.providers_page, name="providers_page"),
    path("providers/<int:provider_id>/", views.provider_profile, name="provider_profile"),
    path("providers/<int:provider_id>/book/", views.book_provider, name="book_provider"),
    path("api/providers/search/", views.provider_search_api, name="provider_search_api"),

    path("provider/documents/", views.upload_verification_document, name="upload_verification_document"),
    path("provider/documents/<int:doc_id>/delete/", views.delete_verification_document, name="delete_verification_document"),

    path("provider/portfolio/", views.upload_portfolio_item, name="upload_portfolio_item"),
    path("provider/portfolio/<int:item_id>/delete/", views.delete_portfolio_item, name="delete_portfolio_item"),

    path("provider/skills/", views.manage_provider_skills, name="manage_provider_skills"),
    path("provider/skills/<int:skill_id>/delete/", views.delete_provider_skill, name="delete_provider_skill"),

    path("booking/create/", views.create_booking, name="create_booking"),
    path("booking/<int:booking_id>/accept/", views.accept_booking, name="accept_booking"),
    path("booking/<int:booking_id>/decline/", views.decline_booking, name="decline_booking"),
    path("booking/<int:booking_id>/start-trip/", views.start_trip, name="start_trip"),
    path("booking/<int:booking_id>/arrived/", views.mark_arrived, name="mark_arrived"),
    path("booking/<int:booking_id>/complete/", views.complete_booking, name="complete_booking"),

    path("chat/", include("messaging.urls")),
    path("reviews/", include("reviews.urls")),
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)