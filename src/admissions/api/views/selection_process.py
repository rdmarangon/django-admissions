from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from admissions.api.serializers.selection_process import (
    SelectionProcessReadSerializer,
    SelectionProcessSaveSerializer,
)
from admissions.services.selection_process.save_selection_process import (
    save_selection_process,
)
from admissions.models import SelectionProcess


class SelectionProcessListView(APIView):
    def get(self, request):
        processes = SelectionProcess.objects.all().order_by("-created_at")
        serializer = SelectionProcessReadSerializer(processes, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = SelectionProcessSaveSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        process = save_selection_process(**serializer.validated_data)

        output_serializer = SelectionProcessReadSerializer(process)
        return Response(output_serializer.data, status=status.HTTP_201_CREATED)
