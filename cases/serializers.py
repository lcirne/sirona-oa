from rest_framework import serializers

from cases.models import Case


class CaseSerializer(serializers.ModelSerializer):
    """Represent a case using the API field names defined in the assignment."""

    patientName = serializers.CharField(source="patient_name", read_only=True)
    studyDate = serializers.DateField(source="study_date", read_only=True)
    claimedAt = serializers.DateTimeField(source="claimed_at", read_only=True)

    class Meta:
        model = Case
        fields = [
            "id",
            "patientName",
            "modality",
            "studyDate",
            "status",
            "report",
            "claimedAt",
        ]
        read_only_fields = fields


class ReportSerializer(serializers.Serializer):
    """Validate the request body used to submit a completed report."""

    report = serializers.CharField(allow_blank=False, trim_whitespace=True)
