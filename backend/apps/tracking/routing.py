from django.urls import re_path

from apps.tracking.consumers import TrackingConsumer

websocket_urlpatterns = [
    re_path(r"ws/tracking/school/(?P<school_id>[^/]+)/$", TrackingConsumer.as_asgi()),
    re_path(r"ws/tracking/vehicle/(?P<vehicle_id>[^/]+)/$", TrackingConsumer.as_asgi()),
]
