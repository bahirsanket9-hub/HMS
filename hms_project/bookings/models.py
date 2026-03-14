from django.db import models
from django.conf import settings
from doctors.models import AvailabilitySlot

# Create your models here.

User = settings.AUTH_USER_MODEL

class Booking(models.Model):

    doctor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='doctor_bookings')
    patient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='patient_bookings')

    slot = models.OneToOneField(AvailabilitySlot, on_delete=models.CASCADE)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.patient} booked {self.slot}"