from django.urls import path
from .views import book_slot, patient_dashboard

urlpatterns = [
    path("book/<int:slot_id>/", book_slot, name="book-slot"),
    path("dashboard/", patient_dashboard, name="patient-dashboard"),
]