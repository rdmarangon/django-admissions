from dataclasses import dataclass
from typing import Optional
from rest_framework.exceptions import ValidationError
from core.session import SessionNamespace
from admissions.models import Person, SelectionProcessVacancy

# Global entry point for the application session
application_session = SessionNamespace(key="application_flow")


@dataclass(frozen=True)
class ApplicationContext:
    vacancy: Optional[SelectionProcessVacancy] = None
    person: Optional[Person] = None


def get_application_context(request, **kwargs) -> ApplicationContext:
    """
    Memoized context loader to prevent redundant database queries
    during a single request lifecycle.
    """
    if not hasattr(request, "_application_context"):
        request._application_context = load_application_context(
            request.session, **kwargs
        )
    return request._application_context


def load_application_context(
    session, *, require_vacancy: bool = False, require_person: bool = False
) -> ApplicationContext:
    """
    Business-specific wrapper to load models from the session state.
    """
    state = application_session.get(session)
    vacancy = None
    person = None

    if require_vacancy:
        v_id = state.get("vacancy_id")
        if not v_id:
            raise ValidationError({"detail": "No vacancy selected."})
        try:
            vacancy = SelectionProcessVacancy.objects.select_related(
                "selection_process"
            ).get(id=v_id)
        except SelectionProcessVacancy.DoesNotExist:
            raise ValidationError({"detail": "Vacancy not found."})

    if require_person:
        p_id = state.get("person_id")
        if not p_id:
            raise ValidationError({"detail": "User identification required."})
        try:
            person = Person.objects.get(id=p_id)
        except Person.DoesNotExist:
            raise ValidationError({"detail": "User not found."})

    return ApplicationContext(vacancy=vacancy, person=person)
