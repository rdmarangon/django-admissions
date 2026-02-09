import json
import hashlib
from django.db import transaction
from django.utils import timezone
from django.db.models import Sum
from admissions.api.serializers.vacancy import VacancyRankedCandidateSerializer
from admissions.models import (
    VacancyResultSnapshot,
    SelectionProcessVacancy,
    PersonVacancyApplication,
)


@transaction.atomic
def generate_vacancy_snapshot(*, vacancy_id):
    """
    Generates the final ranking, creates the snapshot, and returns the serialized data.
    """
    vacancy = SelectionProcessVacancy.objects.get(id=vacancy_id)

    applications = (
        PersonVacancyApplication.objects.filter(
            selection_process_vacancy=vacancy,
            status=PersonVacancyApplication.STATUS_SUBMITTED,
        )
        .annotate(total_points=Sum("evidences__evaluation__points_awarded"))
        .order_by("-total_points")
    )

    ranking_serializer = VacancyRankedCandidateSerializer(applications, many=True)

    result_json = {
        "vacancy_title": vacancy.title,
        "generated_at": timezone.now().isoformat(),
        "ranking": ranking_serializer.data,
    }

    content_string = json.dumps(result_json, sort_keys=True)
    checksum = hashlib.sha256(content_string.encode()).hexdigest()

    snapshot = VacancyResultSnapshot.objects.create(
        selection_process_vacancy=vacancy,
        generated_at=timezone.now(),
        checksum=checksum,
        result_json=result_json,
    )

    return snapshot
