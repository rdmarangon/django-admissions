from django.db import models


class Person(models.Model):
    id = models.BigAutoField(primary_key=True)
    full_name = models.CharField(max_length=255)
    email = models.CharField(unique=True, max_length=254)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = "person"


class SelectionProcess(models.Model):
    STATUS_DRAFT = "DRAFT"
    STATUS_OPEN = "OPEN"
    STATUS_CLOSED = "CLOSED"

    STATUS_CHOICES = [
        (STATUS_DRAFT, "Draft"),
        (STATUS_OPEN, "Open"),
        (STATUS_CLOSED, "Closed"),
    ]

    id = models.BigAutoField(primary_key=True)
    title = models.CharField(max_length=255)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES)
    starts_at = models.DateTimeField(blank=True, null=True)
    ends_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = "selection_process"


class SelectionProcessVacancy(models.Model):
    STATUS_DRAFT = "DRAFT"
    STATUS_OPEN = "OPEN"
    STATUS_CLOSED = "CLOSED"

    STATUS_CHOICES = [
        (STATUS_DRAFT, "Draft"),
        (STATUS_OPEN, "Open"),
        (STATUS_CLOSED, "Closed"),
    ]

    id = models.BigAutoField(primary_key=True)
    selection_process = models.ForeignKey(
        SelectionProcess, models.DO_NOTHING, related_name="vacancies"
    )
    title = models.CharField(max_length=255)
    slots = models.IntegerField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES)
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = "selection_process_vacancy"


class VacancyScoringCriterion(models.Model):
    id = models.BigAutoField(primary_key=True)
    selection_process_vacancy = models.ForeignKey(
        SelectionProcessVacancy, models.DO_NOTHING, related_name="criteria"
    )
    label = models.CharField(max_length=255)
    max_points = models.DecimalField(max_digits=7, decimal_places=2)
    display_order = models.IntegerField()
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = "vacancy_scoring_criterion"
        unique_together = (("selection_process_vacancy", "display_order"),)


class PersonVacancyApplication(models.Model):
    STATUS_DRAFT = "DRAFT"
    STATUS_SUBMITTED = "SUBMITTED"
    STATUS_WITHDRAWN = "WITHDRAWN"

    STATUS_CHOICES = [
        (STATUS_DRAFT, "Draft"),
        (STATUS_SUBMITTED, "Submitted"),
        (STATUS_WITHDRAWN, "Withdrawn"),
    ]

    id = models.BigAutoField(primary_key=True)
    person = models.ForeignKey(Person, models.DO_NOTHING, related_name="applications")
    selection_process_vacancy = models.ForeignKey(
        "SelectionProcessVacancy", models.DO_NOTHING, related_name="applications"
    )
    status = models.CharField(max_length=10, choices=STATUS_CHOICES)
    submitted_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = "person_vacancy_application"
        unique_together = (("person", "selection_process_vacancy"),)


class ApplicationCriterionEvidence(models.Model):
    id = models.BigAutoField(primary_key=True)
    person_vacancy_application = models.ForeignKey(
        "PersonVacancyApplication", models.DO_NOTHING, related_name="evidences"
    )
    vacancy_scoring_criterion = models.ForeignKey(
        "VacancyScoringCriterion", models.DO_NOTHING, related_name="evidences"
    )
    payload = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = "application_criterion_evidence"
        unique_together = (("person_vacancy_application", "vacancy_scoring_criterion"),)


class EvidenceEvaluation(models.Model):
    id = models.BigAutoField(primary_key=True)
    application_criterion_evidence = models.OneToOneField(
        ApplicationCriterionEvidence, models.DO_NOTHING, related_name="evaluation"
    )
    approved = models.BooleanField()
    points_awarded = models.DecimalField(max_digits=7, decimal_places=2)
    justification = models.TextField(blank=True, null=True)
    evaluated_by = models.CharField(max_length=255, blank=True, null=True)
    evaluated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = "evidence_evaluation"


class VacancyResultSnapshot(models.Model):
    id = models.BigAutoField(primary_key=True)
    selection_process_vacancy = models.ForeignKey(
        SelectionProcessVacancy, models.DO_NOTHING, related_name="result_snapshots"
    )
    generated_at = models.DateTimeField()
    checksum = models.CharField(max_length=64)
    result_json = models.JSONField()

    class Meta:
        managed = False
        db_table = "vacancy_result_snapshot"
        unique_together = (("selection_process_vacancy", "checksum"),)
