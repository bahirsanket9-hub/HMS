from django.urls import path
from .views import available_slots, create_slot, doctor_dashboard, doctor_slots, update_slot

urlpatterns = [
    path("create_slot/", create_slot, name="create-slot"),
    path("slots/", available_slots, name="available-slots"),
    path("dashboard/", doctor_dashboard, name="doctor-dashboard"),
    path("update-slot/<int:slot_id>/", update_slot, name="update-slot"),
    path("doctor-slots/<str:username>/", doctor_slots),
]