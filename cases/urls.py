"""URL configuration for the cases API."""

from django.urls import path

from cases import views

app_name = "cases"

urlpatterns = [
    path("cases", views.list_cases, name="list"),
    path("cases/<int:case_id>", views.case_detail, name="detail"),
    path("cases/<int:case_id>/claim", views.claim_case, name="claim"),
    path("cases/<int:case_id>/report", views.submit_report, name="report"),
]
