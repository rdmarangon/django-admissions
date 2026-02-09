from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone
from admissions.api.serializers.vacancy import VacancyScoringCriterionReadSerializer
from admissions.api.mixins import ApplicationFlowMixin
from admissions.logic.context import application_session
from admissions.services.applications.apply_to_vacancy import apply_to_vacancy
from admissions.services.applications.save_application_evidence import (
    save_application_evidence,
)
from admissions.models import PersonVacancyApplication


class VacancyStartView(APIView):
    """
    Step 1: The user selects a vacancy to start the application process.
    This view initializes the session namespace with the vacancy_id.
    """

    permission_classes = []  # Public access for selection

    def post(self, request, vacancy_id):
        # We start the flow by saving the vacancy_id in the session namespace
        application_session.set(request.session, vacancy_id=vacancy_id)

        return Response(
            {
                "message": "Vacancy selected. Session initialized.",
                "vacancy_id": vacancy_id,
            },
            status=status.HTTP_200_OK,
        )


class VacancyApplyView(ApplicationFlowMixin, APIView):
    """
    Step 2: The user submits the final application.
    The ApplicationFlowMixin ensures both vacancy and person are in the session.
    """

    permission_classes = []  # Public access for this exercise
    require_vacancy = True
    require_person = True

    def post(self, request):
        # The mixin has already validated and loaded the context for us
        context = self.application_context

        # Execute the business logic to create the record in the database
        application = apply_to_vacancy(person=context.person, vacancy=context.vacancy)

        # After a successful application, we clear the session to prevent replays
        application_session.reset(request.session)

        return Response(
            {
                "message": "Application submitted successfully!",
                "application_id": application.id,
                "candidate": context.person.full_name,
                "vacancy": context.vacancy.title,
            },
            status=status.HTTP_201_CREATED,
        )


class VacancyCriteriaView(ApplicationFlowMixin, APIView):
    """
    Returns the list of scoring criteria for the vacancy currently in session.
    """

    require_vacancy = True

    def get(self, request):
        vacancy = self.application_context.vacancy
        criteria = vacancy.criteria.all().order_by("display_order")

        serializer = VacancyScoringCriterionReadSerializer(criteria, many=True)

        return Response(serializer.data)


class SubmitEvidenceView(ApplicationFlowMixin, APIView):
    """
    Candidate submits evidence for a specific criterion.
    """

    require_vacancy = True
    require_person = True

    def post(self, request):
        # We need an application record in DRAFT to link evidence
        # Let's create it if it doesn't exist yet
        application = self.get_or_create_draft_application()

        criterion_id = request.data.get("criterion_id")
        payload = request.data.get("payload")

        evidence = save_application_evidence(
            application=application, criterion_id=criterion_id, payload=payload
        )

        return Response(
            {"message": "Evidence saved successfully."}, status=status.HTTP_201_CREATED
        )

    def get_or_create_draft_application(self):
        context = self.application_context

        # This logic ensures we have a record to attach evidence to
        application, _ = PersonVacancyApplication.objects.get_or_create(
            person=context.person,
            selection_process_vacancy=context.vacancy,
            defaults={"status": "DRAFT", "created_at": timezone.now()},
        )
        return application
