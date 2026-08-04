from django.db import models
from django.utils import timezone


class InvalidCaseTransition(Exception):
    """Raised when a case cannot move to the requested queue state."""


class Case(models.Model):
    """An imaging study progressing through the radiologist work queue."""

    class Modality(models.TextChoices):
        CT = "CT", "CT"
        MRI = "MRI", "MRI"
        XR = "XR", "X-Ray"
        US = "US", "Ultrasound"

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        IN_PROGRESS = "IN_PROGRESS", "In progress"
        COMPLETED = "COMPLETED", "Completed"

    patient_name = models.CharField(max_length=255)
    modality = models.CharField(max_length=3, choices=Modality.choices)
    study_date = models.DateField()
    status = models.CharField(
        max_length=11,
        choices=Status.choices,
        default=Status.PENDING,
    )
    report = models.TextField(null=True, blank=True)
    claimed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["study_date"]

    def __str__(self) -> str:
        return f"Case {self.pk}: {self.patient_name} ({self.modality})"

    def transition_to_in_progress(self):
        """Transition a pending case into the radiologist's active queue."""
        if self.status != self.Status.PENDING:
            raise InvalidCaseTransition("Case is not in PENDING status.")

        self.status = self.Status.IN_PROGRESS
        self.claimed_at = timezone.now()
        self.save(update_fields=["status", "claimed_at"])

    def transition_to_completed(self, report: str):
        """Transition an in-progress case to completed with validated report text."""
        if self.status != self.Status.IN_PROGRESS:
            raise InvalidCaseTransition("Case is not in IN_PROGRESS status.")

        self.status = self.Status.COMPLETED
        self.report = report
        self.save(update_fields=["status", "report"])

    def transition_to_pending(self):
        """Transition an in-progress case back to the unclaimed queue."""
        if self.status != self.Status.IN_PROGRESS:
            raise InvalidCaseTransition("Case is not in IN_PROGRESS status.")

        self.status = self.Status.PENDING
        self.claimed_at = None
        self.save(update_fields=["status", "claimed_at"])
