from channels.generic.websocket import AsyncWebsocketConsumer
import json

class ReservationConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        # For this example, client should send the table id as a URL parameter or in query string
        # For simplicity, let's assume URL is: ws://.../ws/reservations/<table_id>/
        self.table_id = self.scope['url_route']['kwargs']['table_id']
        self.group_name = f"table_{self.table_id}"

        # Join group for this table
        await self.channel_layer.group_add(
            self.group_name,
            self.channel_name
        )
        await self.accept()

    async def disconnect(self, close_code):
        # Leave group
        await self.channel_layer.group_discard(
            self.group_name,
            self.channel_name
        )

    # Receive messages from group
    async def send_alert(self, event):
        message = event['message']
        # Send message to WebSocket client
        await self.send(text_data=json.dumps(message))
