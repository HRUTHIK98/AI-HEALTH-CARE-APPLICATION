from django.db import models
from django.contrib.auth.models import User


class MedicalReport(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    report_file = models.FileField(
        upload_to="medical_reports/"
    )

    uploaded_at = models.DateTimeField(
        auto_now_add=True
    )

    summary = models.TextField(
        blank=True
    )

    medicine_information = models.TextField(
        blank=True
    )

    def __str__(self):

        return (
            f"{self.user.username} - "
            f"{self.report_file.name}"
        )