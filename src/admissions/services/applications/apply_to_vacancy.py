from django.db import IntegrityError, transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError
from admissions.models import PersonVacancyApplication


def apply_to_vacancy(*, person, vacancy):
    """
    Finalizes the application process by moving a DRAFT application
    to SUBMITTED status or creating a new one if it doesn't exist.
    """
    if vacancy.status != "OPEN":
        raise ValidationError({"detail": "This vacancy is not open for applications."})

    now = timezone.now()
    if vacancy.selection_process.ends_at and now > vacancy.selection_process.ends_at:
        raise ValidationError(
            {"detail": "The selection process for this vacancy has ended."}
        )

    # Use update_or_create or get + save to handle the existing DRAFT from the evidence step
    application, created = PersonVacancyApplication.objects.get_or_create(
        person=person,
        selection_process_vacancy=vacancy,
        defaults={"status": PersonVacancyApplication.STATUS_DRAFT, "created_at": now},
    )

    # Business Rule: If it's already submitted, don't allow re-submission
    if not created and application.status == PersonVacancyApplication.STATUS_SUBMITTED:
        raise ValidationError({"detail": "You have already applied for this vacancy."})

    # Transition from DRAFT to SUBMITTED
    application.status = PersonVacancyApplication.STATUS_SUBMITTED
    application.submitted_at = now
    application.save()

    return application
