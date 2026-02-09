from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from admissions.api.serializers.person import (
    PersonSubscriptionInputSerializer,
    PersonSubscriptionOutputSerializer,
)
from admissions.logic.context import application_session
from admissions.services.people.find_or_create_person import find_or_create_person


class PersonSubscriptionView(APIView):
    permission_classes = []

    def post(self, request):
        serializer = PersonSubscriptionInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        person = find_or_create_person(**serializer.validated_data)

        application_session.set(request.session, person_id=person.id)

        output_serializer = PersonSubscriptionOutputSerializer(person)
        return Response(output_serializer.data, status=status.HTTP_200_OK)
