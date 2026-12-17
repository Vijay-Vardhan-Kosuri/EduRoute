"""WebSocket consumer for real-time vehicle GPS updates."""

import json

from channels.generic.websocket import AsyncWebsocketConsumer


class TrackingConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.school_id = self.scope["url_route"]["kwargs"].get("school_id")
        self.vehicle_id = self.scope["url_route"]["kwargs"].get("vehicle_id")
        if self.school_id:
            self.group_name = f"tracking_school_{self.school_id}"
        elif self.vehicle_id:
            self.group_name = f"tracking_vehicle_{self.vehicle_id}"
        else:
            self.group_name = "tracking_global"
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def location_update(self, event):
        await self.send(text_data=json.dumps({"event": "location_update", "data": event["data"]}))
