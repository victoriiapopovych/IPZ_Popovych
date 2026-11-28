from rest_framework import serializers

from .models import UniversityEvent


class UniversityEventSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(
        source="created_by.get_full_name",
        read_only=True,
    )

    class Meta:
        model = UniversityEvent
        fields = [
            "id",
            "title",
            "description",
            "location",
            "category",
            "starts_at",
            "ends_at",
            "is_important",
            "created_by",
            "created_by_name",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "created_by",
            "created_at",
            "updated_at",
        ]

    def validate(self, attrs):
        starts_at = attrs.get(
            "starts_at",
            getattr(self.instance, "starts_at", None),
        )

        ends_at = attrs.get(
            "ends_at",
            getattr(self.instance, "ends_at", None),
        )

        if ends_at and starts_at and ends_at <= starts_at:
            raise serializers.ValidationError(
                {
                    "ends_at":
                        "End time must be later than start time."
                }
            )

        return attrs