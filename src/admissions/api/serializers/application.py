from rest_framework import serializers


class ApplicationCreateSerializer(serializers.Serializer):
    email = serializers.EmailField()
    selection_process_vacancy_id = serializers.IntegerField()
