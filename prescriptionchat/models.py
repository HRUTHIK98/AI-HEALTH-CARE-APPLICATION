from django.db import models
from django.contrib.auth.models import User


class Prescription(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    prescription_file = models.FileField(
        upload_to="prescriptions/"
    )

    analysis = models.TextField(
        blank=True
    )

    uploaded_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):

        return (
            f"{self.user.username} - "
            f"{self.prescription_file.name}"
        )