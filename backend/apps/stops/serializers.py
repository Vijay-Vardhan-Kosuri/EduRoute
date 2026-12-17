from rest_framework import serializers

from apps.stops.models import BusStop


class BusStopSerializer(serializers.ModelSerializer):
    student_count = serializers.SerializerMethodField()

    class Meta:
        model = BusStop
        fields = [
            "id",
            "school",
            "code",
            "name",
            "landmark",
            "zone",
            "latitude",
            "longitude",
            "default_pickup_time",
            "default_dropoff_time",
            "is_active",
            "student_count",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]
        extra_kwargs = {"school": {"required": False}}

    def get_student_count(self, obj) -> int:
        return obj.pickup_allocations.filter(is_active=True, is_deleted=False).count()
