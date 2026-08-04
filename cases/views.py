from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.shortcuts import get_object_or_404

from cases.models import Case, InvalidCaseTransition
from cases.serializers import CaseSerializer, ReportSerializer

@api_view(["GET"])
def list_cases(request):
    """
    Return all cases , first ordering by status if included
    in request and then ordering by studyDate.
    """
    cases = Case.objects.all()
    case_status = request.query_params.get("status")

    if case_status:
        if case_status not in Case.Status.values:
            return Response(
                {"status": ["Unsupported status."]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        cases = cases.filter(status=case_status)

    return Response(CaseSerializer(cases, many=True).data)


@api_view(["GET"])
def case_detail(request, case_id: int):
    """
    Get a single case by case_id.
    """
    case = get_object_or_404(Case, pk=case_id)
    return Response(CaseSerializer(case).data)


@api_view(["POST", "DELETE"])
def claim_case(request, case_id: int):
    """
    Claim or unclaim a case by changing its queue status.
    """
    case = get_object_or_404(Case, pk=case_id)

    try:
        if request.method == "POST":
            case.transition_to_in_progress()
        else:
            case.transition_to_pending()
    except InvalidCaseTransition as error:
        return Response(
            {"error": str(error)},
            status=status.HTTP_409_CONFLICT,
        )

    return Response(CaseSerializer(case).data)


@api_view(["POST"])
def submit_report(request, case_id: int):
    """
    Submit a report for an in progress case case
    by case_id to change its status to complete.
    """
    case = get_object_or_404(Case, pk=case_id)

    report_serializer = ReportSerializer(data=request.data)
    report_serializer.is_valid(raise_exception=True)

    try:
        case.transition_to_completed(report_serializer.validated_data["report"])
    except InvalidCaseTransition as error:
        return Response(
            {"error": str(error)},
            status=status.HTTP_409_CONFLICT,
        )

    return Response(CaseSerializer(case).data)
