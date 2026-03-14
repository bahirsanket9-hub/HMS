from django.db import models
from django.conf import settings
# Create your models here.

User = settings.AUTH_USER_MODEL
class AvailabilitySlot(models.Model):
    doctor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='slots')
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_booked = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.doctor} | {self.date} {self.start_time}-{self.end_time}"
    
    
    