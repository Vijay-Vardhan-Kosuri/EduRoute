from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from apps.authorization.permissions import HasPermission, SchoolIsolationMixin
from apps.stops.models import BusStop
from apps.stops.serializers import BusStopSerializer


class BusStopViewSet(SchoolIsolationMixin, viewsets.ModelViewSet):
    serializer_class = BusStopSerializer
    search_fields = ["code", "name", "landmark", "zone"]
    filterset_fields = ["school", "zone", "is_active"]
    ordering_fields = ["name", "code", "zone"]

    def get_queryset(self):
        qs = BusStop.objects.select_related("school")
        return self.get_school_scoped_queryset(qs)

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsAuthenticated(), HasPermission("stops.manage")]
        return [IsAuthenticated(), HasPermission("stops.view")]

    def perform_create(self, serializer):
        self.assign_school_on_create(serializer)

    def perform_destroy(self, instance):
        instance.soft_delete()
