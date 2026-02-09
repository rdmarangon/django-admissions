from rest_framework import serializers
from admissions.models import Person


class PersonSubscriptionInputSerializer(serializers.Serializer):
    full_name = serializers.CharField(max_length=255)
    email = serializers.EmailField()


class PersonSubscriptionOutputSerializer(serializers.ModelSerializer):
    class Meta:
        model = Person
        fields = ["full_name", "email"]
        read_only_fields = fields
