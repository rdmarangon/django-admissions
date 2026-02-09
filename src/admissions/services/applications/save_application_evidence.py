from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError
from admissions.models import ApplicationCriterionEvidence, VacancyScoringCriterion


@transaction.atomic
def save_application_evidence(*, application, criterion_id, payload):
    """
    Persists a candidate's evidence for a specific vacancy criterion.
    Ensures the criterion belongs to the vacancy the candidate is applying for.
    """
    # 1. Validation: Does this criterion belong to the right vacancy?
    try:
        criterion = VacancyScoringCriterion.objects.get(
            id=criterion_id,
            selection_process_vacancy=application.selection_process_vacancy,
        )
    except VacancyScoringCriterion.DoesNotExist:
        raise ValidationError({"detail": "Invalid criterion for this vacancy."})

    now = timezone.now()

    # 2. Update or Create the evidence
    evidence, created = ApplicationCriterionEvidence.objects.update_or_create(
        person_vacancy_application=application,
        vacancy_scoring_criterion=criterion,
        defaults={
            "payload": payload,
            "updated_at": now,
            "created_at": (
                now
                if not ApplicationCriterionEvidence.objects.filter(
                    person_vacancy_application=application,
                    vacancy_scoring_criterion=criterion,
                ).exists()
                else None
            ),
        },
    )

    if not created:
        # If it was an update, the DB field remains untouched
        pass

    return evidence
