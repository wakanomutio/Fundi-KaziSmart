import json
from channels.generic.websocket import AsyncWebsocketConsumer
from asgiref.sync import sync_to_async
from .models import MessageThread, Message


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.thread_id = self.scope["url_route"]["kwargs"]["thread_id"]
        self.room_group_name = f"chat_{self.thread_id}"

        user = self.scope["user"]
        if not user.is_authenticated:
            await self.close()
            return

        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        data = json.loads(text_data)
        body = data.get("body", "").strip()
        user = self.scope["user"]

        if not body:
            return

        message = await self.save_message(user.id, self.thread_id, body)

        await self.channel_layer.group_send(
            self.room_group_name,
            {
                "type": "chat_message",
                "username": user.username,
                "body": message["body"],
                "sent_at": message["sent_at"],
            }
        )

    async def chat_message(self, event):
        await self.send(text_data=json.dumps({
            "username": event["username"],
            "body": event["body"],
            "sent_at": event["sent_at"],
        }))

    @sync_to_async
    def save_message(self, user_id, thread_id, body):
        thread = MessageThread.objects.get(id=thread_id)
        message = Message.objects.create(
            thread=thread,
            sender_user_id=user_id,
            body=body
        )
        return {
            "body": message.body,
            "sent_at": message.sent_at.strftime("%Y-%m-%d %H:%M:%S"),
        }