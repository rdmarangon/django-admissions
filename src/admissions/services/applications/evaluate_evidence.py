from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError
from admissions.models import EvidenceEvaluation, ApplicationCriterionEvidence


@transaction.atomic
def evaluate_evidence(
    *, evidence_id, approved, points_awarded, justification, evaluated_by
):
    """
    Evaluates a piece of evidence submitted by a candidate.
    """
    evidence = ApplicationCriterionEvidence.objects.get(id=evidence_id)

    max_allowed = evidence.vacancy_scoring_criterion.max_points
    if points_awarded > max_allowed:
        raise ValidationError(
            f"Points awarded ({points_awarded}) cannot exceed max points ({max_allowed})."
        )

    # OneToOneField: If already exists, we update it
    evaluation, _ = EvidenceEvaluation.objects.update_or_create(
        application_criterion_evidence=evidence,
        defaults={
            "approved": approved,
            "points_awarded": points_awarded,
            "justification": justification,
            "evaluated_by": evaluated_by,
            "evaluated_at": timezone.now(),
        },
    )
    return evaluation
