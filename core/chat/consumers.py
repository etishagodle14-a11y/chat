import json
import time
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth.models import User
from .models import Message  # Apne message model ka naam check kar lein

class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_name = self.scope['url_route']['kwargs']['room_name']
        self.room_group_name = f'chat_{self.room_name}'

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
        action = data.get('action', 'message')

        if action == 'message':
            message = data['message']
            username = data['username']

            # Database me save karein
            msg_id = await self.save_message(username, self.room_name, message)

            # Poore group ko data broadcast karein
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'chat_message',
                    'action': 'message',
                    'message': message,
                    'username': username,
                    'message_id': msg_id
                }
            )
        
        elif action == 'delete':
            msg_id = data['message_id']
            await self.delete_message_db(msg_id)

            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'chat_delete',
                    'action': 'delete',
                    'message_id': msg_id
                }
            )

    # Yeh method dusre connected users tak data live pahuchega
    async def chat_message(self, event):
        await self.send(text_data=json.dumps({
            'action': event['action'],
            'message': event['message'],
            'username': event['username'],
            'message_id': event['message_id']
        }))

    async def chat_delete(self, event):
        await self.send(text_data=json.dumps({
            'action': event['action'],
            'message_id': event['message_id']
        }))

    @database_sync_to_async
    def save_message(self, username, room_name, message):
        try:
            user = User.objects.get(username=username)
            obj = Message.objects.create(user=user, room_name=room_name, content=message)
            return obj.id
        except Exception:
            # Agar kisi wajah se db layer me id miss ho, toh instant fallback timestamp id dein
            return int(time.time() * 1000)

    @database_sync_to_async
    def delete_message_db(self, msg_id):
        try:
            Message.objects.filter(id=msg_id).delete()
        except Exception:
            pass