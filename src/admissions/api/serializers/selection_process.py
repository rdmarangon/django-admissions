from rest_framework import serializers
from admissions.models import SelectionProcess


class SelectionProcessReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = SelectionProcess

        fields = ["id", "title", "status", "starts_at", "ends_at"]
        read_only_fields = fields


class SelectionProcessSaveSerializer(serializers.ModelSerializer):
    """
    Serializer for creating or updating Selection Processes.
    Focuses on input validation before calling the business service.
    """

    class Meta:
        model = SelectionProcess

        fields = ["title", "status", "starts_at", "ends_at"]

    def validate_title(self, value):
        if len(value) < 5:
            raise serializers.ValidationError(
                "The title is too short for a selection process."
            )
        return value

    def validate(self, data):
        """
        Cross-field validation: Ensuring starts_at is before ends_at.
        """
        starts_at = data.get("starts_at")
        ends_at = data.get("ends_at")

        if starts_at and ends_at and starts_at > ends_at:
            raise serializers.ValidationError(
                {"ends_at": "The closing date cannot be earlier than the opening date."}
            )
        return data
