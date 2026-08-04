from datetime import date

from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from cases.models import Case


class CaseApiTests(APITestCase):
    def make_case(self, state=Case.Status.PENDING, report=None):
        return Case.objects.create(
            patient_name="Jane Smith",
            modality=Case.Modality.CT,
            study_date=date(2024, 11, 1),
            status=state,
            report=report,
            claimed_at=timezone.now() if state != Case.Status.PENDING else None,
        )

    def test_claim_pending(self):
        case = self.make_case()

        # reverse(): resolves url names instead of hardcoding string paths
        response = self.client.post(reverse("cases:claim", args=[case.id]), format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["status"], Case.Status.IN_PROGRESS)
        self.assertIsNotNone(response.data["claimedAt"])
        case.refresh_from_db()
        self.assertEqual(case.status, Case.Status.IN_PROGRESS)
        self.assertIsNotNone(case.claimed_at)

    def test_claim_missing(self):
        response = self.client.post(reverse("cases:claim", args=[9999]), format="json")

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_unclaim_in_progress(self):
        case = self.make_case(Case.Status.IN_PROGRESS)

        response = self.client.delete(reverse("cases:claim", args=[case.id]))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["status"], Case.Status.PENDING)
        self.assertIsNone(response.data["claimedAt"])
        case.refresh_from_db()
        self.assertEqual(case.status, Case.Status.PENDING)
        self.assertIsNone(case.claimed_at)

    def test_get_case(self):
        case = self.make_case()

        response = self.client.get(reverse("cases:detail", args=[case.id]))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.data,
            {
                "id": case.id,
                "patientName": "Jane Smith",
                "modality": "CT",
                "studyDate": "2024-11-01",
                "status": "PENDING",
                "report": None,
                "claimedAt": None,
            },
        )

    def test_get_missing_case(self):
        response = self.client.get(reverse("cases:detail", args=[9999]))

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_claim_unavailable(self):
        for state in (Case.Status.IN_PROGRESS, Case.Status.COMPLETED):
            with self.subTest(state=state):
                case = self.make_case(state)

                response = self.client.post(reverse("cases:claim", args=[case.id]), format="json")

                self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)
                case.refresh_from_db()
                self.assertEqual(case.status, state)

    def test_report_in_progress(self):
        case = self.make_case(Case.Status.IN_PROGRESS)
        report = "No acute cardiopulmonary abnormality."

        response = self.client.post(
            reverse("cases:report", args=[case.id]),
            {"report": report},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        case.refresh_from_db()
        self.assertEqual(case.status, Case.Status.COMPLETED)
        self.assertEqual(case.report, report)

    def test_report_unavailable(self):
        for state in (Case.Status.PENDING, Case.Status.COMPLETED):
            with self.subTest(state=state):
                case = self.make_case(state)

                response = self.client.post(
                    reverse("cases:report", args=[case.id]),
                    {"report": "Example report"},
                    format="json",
                )

                self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)
                case.refresh_from_db()
                self.assertEqual(case.status, state)

    def test_report_empty(self):
        case = self.make_case(Case.Status.IN_PROGRESS)

        response = self.client.post(reverse("cases:report", args=[case.id]), {}, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        case.refresh_from_db()
        self.assertEqual(case.status, Case.Status.IN_PROGRESS)
        self.assertIsNone(case.report)
