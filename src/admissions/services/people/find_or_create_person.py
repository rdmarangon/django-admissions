from django.db import transaction
from admissions.models import Person


@transaction.atomic
def find_or_create_person(*, full_name, email):
    person, _ = Person.objects.update_or_create(
        email=email,
        defaults={
            "full_name": full_name,
        },
    )
    return person
