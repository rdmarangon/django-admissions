from admissions.logic.context import get_application_context


class ApplicationFlowMixin:
    """
    Injects the application context into the view automatically.
    """

    require_vacancy = False
    require_person = False

    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)
        self.application_context = get_application_context(
            request,
            require_vacancy=self.require_vacancy,
            require_person=self.require_person,
        )
