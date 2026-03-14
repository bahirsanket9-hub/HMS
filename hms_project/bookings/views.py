from django.db import transaction
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from doctors.models import AvailabilitySlot
from .models import Booking
from .google_calendar import create_calendar_event
import requests


@csrf_exempt
@login_required
@transaction.atomic
def book_slot(request, slot_id):
    """
    Book a slot for the logged-in patient.
    Uses select_for_update to avoid race conditions.
    """
    if request.method != "POST":
        return JsonResponse({"error": "Only POST allowed"}, status=405)

    # Only patients can book
    if getattr(request.user, "role", None) != "patient":
        return JsonResponse({"error": "Only patients can book slots"}, status=403)

    # Lock the slot row during booking to prevent race conditions
    try:
        slot = (
            AvailabilitySlot.objects.select_for_update()
            .select_related("doctor")
            .get(id=slot_id)
        )
    except AvailabilitySlot.DoesNotExist:
        return JsonResponse({"error": "Slot not found"}, status=404)

    if slot.is_booked:
        return JsonResponse({"message": "Slot already booked"}, status=400)

    booking = Booking.objects.create(
        doctor=slot.doctor,
        patient=request.user,
        slot=slot,
    )

    slot.is_booked = True
    slot.save()
    start_time = f"{slot.date}T{slot.start_time}"
    end_time = f"{slot.date}T{slot.end_time}"

    create_calendar_event(
        summary=f"Appointment with Dr. {slot.doctor.username}",
        start_time=start_time,
        end_time=end_time,
        doctor_email=slot.doctor.email,
        patient_email=request.user.email
    )

    # Call serverless email service: send detailed confirmation to BOTH patient and doctor
    try:
        requests.post(
            "http://localhost:3000/dev/send-email",
            json={
                "action": "BOOKING_CONFIRMATION",
                "patient_email": request.user.email,
                "doctor_email": slot.doctor.email,
                "patient_name": request.user.get_full_name() or request.user.username,
                "doctor_name": slot.doctor.get_full_name() or slot.doctor.username,
                "date": slot.date.isoformat(),
                "start_time": slot.start_time.strftime("%H:%M:%S"),
                "end_time": slot.end_time.strftime("%H:%M:%S"),
            },
            timeout=5,
        )
    except requests.RequestException:
        # For local demo, don't fail booking if email service is down
        pass

    return JsonResponse({"message": "Booking successful", "booking_id": booking.id})


@login_required
def patient_dashboard(request):
    """
    Simple patient dashboard showing their bookings.
    """
    if getattr(request.user, "role", None) != "patient":
        return JsonResponse({"error": "Only patients can view this dashboard"}, status=403)

    bookings = (
        Booking.objects.filter(patient=request.user)
        .select_related("doctor", "slot")
        .order_by("-created_at")
    )
    data = [
        {
            "doctor": b.doctor.username,
            "date": b.slot.date,
            "start_time": b.slot.start_time,
            "end_time": b.slot.end_time,
            "slot_id": b.slot.id,
            "booking_id": b.id,
        }
        for b in bookings
    ]
    return JsonResponse({"patient": request.user.username, "bookings": data})