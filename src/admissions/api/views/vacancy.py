from django.shortcuts import get_object_or_404

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from admissions.api.serializers.vacancy import (
    SelectionProcessVacancyReadSerializer,
    SelectionProcessVacancySaveSerializer,
    VacancyScoringCriterionSaveSerializer,
    VacancyScoringCriterionReadSerializer,
    VacancyResultSnapshotReadSerializer,
)
from admissions.services.vacancies.save_vacancy import save_vacancy
from admissions.services.vacancies.save_vacancy_criterion import save_vacancy_criterion
from admissions.services.vacancies.generate_vacancy_snapshot import (
    generate_vacancy_snapshot,
)
from admissions.models import SelectionProcessVacancy


class VacancyManagementView(APIView):
    def get(self, request):
        vacancies = SelectionProcessVacancy.objects.all().select_related(
            "selection_process"
        )
        serializer = SelectionProcessVacancyReadSerializer(vacancies, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = SelectionProcessVacancySaveSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        vacancy = save_vacancy(**serializer.validated_data)

        output_serializer = SelectionProcessVacancyReadSerializer(vacancy)
        return Response(output_serializer.data, status=status.HTTP_201_CREATED)


class VacancyCriterionManagementView(APIView):
    def post(self, request, vacancy_id):
        vacancy = get_object_or_404(SelectionProcessVacancy, id=vacancy_id)

        serializer = VacancyScoringCriterionSaveSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        criterion = save_vacancy_criterion(vacancy=vacancy, **serializer.validated_data)

        output_serializer = VacancyScoringCriterionReadSerializer(criterion)
        return Response(output_serializer.data, status=status.HTTP_201_CREATED)


class VacancySnapshotView(APIView):
    def post(self, request, vacancy_id):
        snapshot = generate_vacancy_snapshot(vacancy_id=vacancy_id)
        serializer = VacancyResultSnapshotReadSerializer(snapshot)

        return Response(serializer.data, status=status.HTTP_201_CREATED)
