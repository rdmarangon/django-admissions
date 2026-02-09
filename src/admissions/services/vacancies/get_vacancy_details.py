from django.db import transaction
from rest_framework.exceptions import ValidationError
from admissions.models import SelectionProcessVacancy


@transaction.atomic
def get_vacancy_details(*, vacancy_id: int) -> SelectionProcessVacancy:
    """
    Fetches a vacancy with its selection process data.
    """
    try:
        return SelectionProcessVacancy.objects.select_related("selection_process").get(
            id=vacancy_id
        )
    except SelectionProcessVacancy.DoesNotExist:
        raise ValidationError({"detail": "Vacancy not found."})
