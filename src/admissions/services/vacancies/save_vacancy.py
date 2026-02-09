from django.db import transaction
from django.utils import timezone
from admissions.models import SelectionProcessVacancy


@transaction.atomic
def save_vacancy(*, title, slots, status, selection_process, vacancy_id=None):
    """
    Service to persist vacancy data.
    Assumes data has already been validated by a serializer.
    """
    defaults = {
        "selection_process": selection_process,
        "title": title,
        "slots": slots,
        "status": status,
    }

    # Do not touch created_at on updates
    if not vacancy_id:
        defaults["created_at"] = timezone.now()

    vacancy, _ = SelectionProcessVacancy.objects.update_or_create(
        id=vacancy_id,
        defaults=defaults,
    )

    return vacancy
