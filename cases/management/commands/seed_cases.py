from datetime import date, datetime

from django.core.management.base import BaseCommand
from django.utils import timezone

from cases.models import Case


class Command(BaseCommand):
    help = "Create the initial imaging cases without duplicating existing records."

    def handle(self, *args, **options):
        cases = [
            {
                "patient_name": "Jane Smith",
                "modality": Case.Modality.CT,
                "study_date": date(2024, 11, 1),
                "status": Case.Status.PENDING,
            },
            {
                "patient_name": "Robert Johnson",
                "modality": Case.Modality.MRI,
                "study_date": date(2024, 11, 2),
                "status": Case.Status.PENDING,
            },
            {
                "patient_name": "Maria Garcia",
                "modality": Case.Modality.XR,
                "study_date": date(2024, 11, 3),
                "status": Case.Status.PENDING,
            },
            {
                "patient_name": "David Lee",
                "modality": Case.Modality.US,
                "study_date": date(2024, 11, 4),
                "status": Case.Status.PENDING,
            },
            {
                "patient_name": "Aisha Patel",
                "modality": Case.Modality.CT,
                "study_date": date(2024, 11, 5),
                "status": Case.Status.PENDING,
            },
            {
                "patient_name": "Michael Brown",
                "modality": Case.Modality.MRI,
                "study_date": date(2024, 11, 6),
                "status": Case.Status.PENDING,
            },
            {
                "patient_name": "Emily Wilson",
                "modality": Case.Modality.XR,
                "study_date": date(2024, 11, 7),
                "status": Case.Status.IN_PROGRESS,
                "claimed_at": timezone.make_aware(datetime(2024, 11, 7, 9, 30)),
            },
            {
                "patient_name": "James Anderson",
                "modality": Case.Modality.US,
                "study_date": date(2024, 11, 8),
                "status": Case.Status.COMPLETED,
                "claimed_at": timezone.make_aware(datetime(2024, 11, 8, 8, 15)),
                "report": "No acute abnormality identified.",
            },
        ]

        created_count = 0
        for case_data in cases:
            lookup = {
                "patient_name": case_data["patient_name"],
                "modality": case_data["modality"],
                "study_date": case_data["study_date"],
            }
            _, created = Case.objects.get_or_create(defaults=case_data, **lookup)
            created_count += created

        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded {created_count} case(s); {len(cases) - created_count} already existed."
            )
        )
