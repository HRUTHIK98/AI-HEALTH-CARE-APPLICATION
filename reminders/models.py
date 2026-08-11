from django.db import models
from django.contrib.auth.models import User


class MedicineReminder(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    medicine_name = models.CharField(
        max_length=200
    )

    dosage = models.CharField(
        max_length=100,
        blank=True
    )

    reminder_time = models.TimeField()

    start_date = models.DateField()

    end_date = models.DateField()

    notes = models.TextField(
        blank=True
    )

    is_taken = models.BooleanField(
        default=False
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.medicine_name