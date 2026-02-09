from django.db import transaction
from django.utils import timezone
from admissions.models import VacancyScoringCriterion, SelectionProcessVacancy


@transaction.atomic
def save_vacancy_criterion(
    *,
    vacancy: SelectionProcessVacancy,
    label: str,
    max_points: float,
    display_order: int
):
    """
    Persists a scoring criterion. Receives validated data from the caller.
    """

    criterion = VacancyScoringCriterion.objects.create(
        selection_process_vacancy=vacancy,
        label=label,
        max_points=max_points,
        display_order=display_order,
        created_at=timezone.now(),
    )
    return criterion
