from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.utils.timezone import now
from django.contrib.auth import get_user_model
from .models import AvailabilitySlot
import json

User = get_user_model()


@csrf_exempt
@login_required
def create_slot(request):
    """
    Create an availability slot for the currently logged-in doctor.
    Ensures only doctors can create and they can only manage their own slots.
    """
    if request.method != "POST":
        return JsonResponse({"error": "Only POST allowed"}, status=405)

    if getattr(request.user, "role", None) != "doctor":
        return JsonResponse({"error": "Only doctors can create slots"}, status=403)

    data = json.loads(request.body or "{}")

    slot = AvailabilitySlot.objects.create(
        doctor=request.user,
        date=data.get("date"),
        start_time=data.get("start_time"),
        end_time=data.get("end_time"),
    )

    return JsonResponse(
        {
            "message": "Slot created successfully",
            "doctor": request.user.username,
            "slot_id": slot.id,
        }
    )


@csrf_exempt
@login_required
def update_slot(request, slot_id):

    if request.method != "POST":
        return JsonResponse({"error": "Only POST allowed"}, status=405)

    data = json.loads(request.body)

    doctor = request.user

    try:
        slot = AvailabilitySlot.objects.get(id=slot_id, doctor=doctor)
    except AvailabilitySlot.DoesNotExist:
        return JsonResponse(
            {"error": "Slot not found or does not belong to this doctor"},
            status=404
        )

    slot.date = data.get("date", slot.date)
    slot.start_time = data.get("start_time", slot.start_time)
    slot.end_time = data.get("end_time", slot.end_time)

    slot.save()

    return JsonResponse({"message": "Slot updated successfully"})


def doctor_slots(request, username):

    try:
        doctor = User.objects.get(username=username, role="doctor")
    except User.DoesNotExist:
        return JsonResponse({"error": "Doctor not found"}, status=404)

    slots = AvailabilitySlot.objects.filter(doctor=doctor)

    data = [
        {
            "date": slot.date,
            "start_time": slot.start_time,
            "end_time": slot.end_time,
            "is_booked": slot.is_booked,
            "slot_id": slot.id
        }
        for slot in slots
    ]

    return JsonResponse(data, safe=False)


def available_slots(request):
    """
    Public endpoint: list all future, unbooked slots for patients to browse.
    """
    slots = AvailabilitySlot.objects.filter(
        is_booked=False,
        date__gte=now().date(),
    ).select_related("doctor")

    data = [
        {
            "doctor": slot.doctor.username,
            "date": slot.date,
            "start_time": slot.start_time,
            "end_time": slot.end_time,
            "slot_id": slot.id,
        }
        for slot in slots
    ]

    return JsonResponse(data, safe=False)


@login_required
def doctor_dashboard(request):
    """
    Simple doctor dashboard showing their own slots and bookings.
    """
    if getattr(request.user, "role", None) != "doctor":
        return JsonResponse({"error": "Only doctors can view this dashboard"}, status=403)

    slots = AvailabilitySlot.objects.filter(doctor=request.user).order_by("date", "start_time")
    data = [
        {
            "date": s.date,
            "start_time": s.start_time,
            "end_time": s.end_time,
            "is_booked": s.is_booked,
            "slot_id": s.id,
        }
        for s in slots
    ]
    return JsonResponse({"doctor": request.user.username, "slots": data})
