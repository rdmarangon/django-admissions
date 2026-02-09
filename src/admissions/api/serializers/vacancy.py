from rest_framework import serializers
from admissions.models import (
    PersonVacancyApplication,
    SelectionProcess,
    SelectionProcessVacancy,
    VacancyResultSnapshot,
    VacancyScoringCriterion,
)


class SelectionProcessVacancyReadSerializer(serializers.ModelSerializer):
    selection_process_title = serializers.CharField(
        source="selection_process.title", read_only=True
    )

    class Meta:
        model = SelectionProcessVacancy

        exclude = ["created_at"]
        read_only_fields = ["id", "selection_process_title", "title", "slots", "status"]


class SelectionProcessVacancySaveSerializer(serializers.ModelSerializer):
    # DRF will validate only if the ID exists (before calling the service)
    selection_process_id = serializers.PrimaryKeyRelatedField(
        queryset=SelectionProcess.objects.filter(status="OPEN"),  # Lazy evaluation
        source="selection_process",
        write_only=True,
    )

    class Meta:
        model = SelectionProcessVacancy

        fields = ["title", "slots", "status", "selection_process_id"]

    def validate_slots(self, value):
        if value <= 0:
            raise serializers.ValidationError("A vacancy must have at least one slot.")
        return value


class VacancyScoringCriterionReadSerializer(serializers.ModelSerializer):
    """
    Serializer to display criteria to the candidate.
    """

    class Meta:
        model = VacancyScoringCriterion

        fields = ["id", "label", "max_points", "display_order"]
        read_only_fields = fields


class VacancyScoringCriterionSaveSerializer(serializers.ModelSerializer):
    class Meta:
        model = VacancyScoringCriterion
        # 'selection_process_vacancy' comes from URL
        fields = ["label", "max_points", "display_order"]

    def validate_max_points(self, value):
        if value <= 0:
            raise serializers.ValidationError("Max points must be greater than zero.")
        return value


class VacancyResultSnapshotReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = VacancyResultSnapshot
        fields = ["id", "generated_at", "checksum", "result_json"]
        read_only_fields = fields


class VacancyRankedCandidateSerializer(serializers.ModelSerializer):
    candidate_name = serializers.CharField(source="person.full_name")
    candidate_email = serializers.EmailField(source="person.email")
    total_score = serializers.SerializerMethodField()

    class Meta:
        model = PersonVacancyApplication
        fields = ["application_id", "candidate_name", "candidate_email", "total_score"]

    def get_total_score(self, obj):
        # Value comes from service, on annotation 'total_points'
        return float(getattr(obj, "total_points", 0) or 0)
