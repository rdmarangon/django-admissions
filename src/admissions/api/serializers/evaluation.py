from rest_framework import serializers
from admissions.models import EvidenceEvaluation


class EvidenceEvaluationReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = EvidenceEvaluation
        fields = [
            "id",
            "approved",
            "points_awarded",
            "justification",
            "evaluated_by",
            "evaluated_at",
        ]
        read_only_fields = fields


class EvidenceEvaluationSaveSerializer(serializers.ModelSerializer):
    class Meta:
        model = EvidenceEvaluation
        # evidence_id comes from URL
        fields = ["approved", "points_awarded", "justification", "evaluated_by"]

    def validate_points_awarded(self, value):
        if value < 0:
            raise serializers.ValidationError("Points awarded cannot be negative.")
        return value
