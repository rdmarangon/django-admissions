from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from admissions.models import ApplicationCriterionEvidence
from admissions.api.serializers.evaluation import (
    EvidenceEvaluationSaveSerializer,
    EvidenceEvaluationReadSerializer,
)
from admissions.services.applications.evaluate_evidence import evaluate_evidence


class EvidenceEvaluationView(APIView):
    """
    Endpoint for reviewers to grade a specific piece of evidence.
    """

    def post(self, request, evidence_id):
        evidence = get_object_or_404(ApplicationCriterionEvidence, id=evidence_id)

        serializer = EvidenceEvaluationSaveSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        evaluation = evaluate_evidence(
            evidence_id=evidence.id, **serializer.validated_data
        )

        output_serializer = EvidenceEvaluationReadSerializer(evaluation)
        return Response(output_serializer.data, status=status.HTTP_201_CREATED)
