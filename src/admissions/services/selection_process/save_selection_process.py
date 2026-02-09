# admissions/services/vacancies/save_selection_process.py
from django.db import transaction
from django.utils import timezone
from admissions.models import SelectionProcess


@transaction.atomic
def save_selection_process(*, title, status="DRAFT", starts_at=None, ends_at=None):
    """
    Creates a new Selection Process.
    Required to provide a parent for Vacancies in the integration flow.
    """
    now = timezone.now()

    return SelectionProcess.objects.create(
        title=title,
        status=status,
        starts_at=starts_at or now,
        ends_at=ends_at,
        created_at=now,
    )
