# admissions/api/urls.py
from django.urls import path
from admissions.api.views.selection_process import SelectionProcessListView
from admissions.api.views.vacancy import (
    VacancyManagementView,
    VacancyCriterionManagementView,
    VacancySnapshotView,
)
from admissions.api.views.application import (
    VacancyStartView,
    VacancyCriteriaView,
    SubmitEvidenceView,
    VacancyApplyView,
)
from admissions.api.views.person_subscription import PersonSubscriptionView
from admissions.api.views.evaluation import EvidenceEvaluationView

urlpatterns = [
    # --- Administrative Management (Backoffice) ---
    # Used by HR/Admin to setup the selection processes and grade candidates.
    path(
        "management/selection-processes/",
        SelectionProcessListView.as_view(),
        name="process-list",
    ),
    path("management/vacancies/", VacancyManagementView.as_view(), name="vacancy-mgmt"),
    path(
        "management/vacancies/<int:vacancy_id>/criteria/",
        VacancyCriterionManagementView.as_view(),
        name="vacancy-criteria-mgmt",
    ),
    path(
        "management/evidence/<int:evidence_id>/evaluate/",
        EvidenceEvaluationView.as_view(),
        name="evidence-evaluate",
    ),
    path(
        "management/vacancies/<int:vacancy_id>/snapshot/",
        VacancySnapshotView.as_view(),
        name="vacancy-snapshot",
    ),
    # --- Candidate Experience (Application Wizard) ---
    # Stateful endpoints that guide the candidate through the application funnel.
    # Entry point: Selects the vacancy and initializes session
    path(
        "apply/start/<int:vacancy_id>/", VacancyStartView.as_view(), name="apply-start"
    ),
    # Identity: Link the person to the current session
    path("apply/identify/", PersonSubscriptionView.as_view(), name="apply-identify"),
    # Requirements: List what the candidate needs to answer
    path("apply/criteria/", VacancyCriteriaView.as_view(), name="apply-criteria-list"),
    # Engagement: Submit answers/evidence for each criterion
    path("apply/evidence/", SubmitEvidenceView.as_view(), name="apply-evidence-submit"),
    # Conclusion: Finalize the application and clear session state
    path("apply/submit/", VacancyApplyView.as_view(), name="apply-submit"),
]
