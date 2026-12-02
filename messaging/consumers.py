import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth import get_user_model
from .models import Conversation, Message

User = get_user_model()

class ChatConsumer(AsyncWebsocketConsumer):

    async def connect(self):
        self.user = self.scope['user']

        if not self.user.is_authenticated:
            await self.close()
            return

        self.conversation_id = self.scope['url_route']['kwargs']['conversation_id']
        self.room_group_name = f'chat_{self.conversation_id}'

        is_participant = await self.check_participant()
        if not is_participant:
            await self.close()
            return

        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        await self.accept()

    async def disconnect(self, close_code):
        if hasattr(self, 'room_group_name'):
            await self.channel_layer.group_discard(
                self.room_group_name,
                self.channel_name
            )

    async def receive(self, text_data=None, bytes_data=None):
        if text_data is None:
            await self.invalid_message('Chat accepts JSON text messages only.')
            return
        try:
            data = json.loads(text_data)
        except (json.JSONDecodeError, RecursionError):
            await self.invalid_message('Invalid chat message.')
            return
        if not isinstance(data, dict):
            await self.invalid_message('Chat messages must be JSON objects.')
            return
        message_type = data.get('type')

        if message_type == 'ping':
            await self.send(text_data=json.dumps({'type': 'pong'}))
        elif message_type == 'chat_message':
            content = data.get('content', '')
            if not isinstance(content, str):
                await self.invalid_message('Message content must be text.')
                return
            content = content.strip()
            if not content:
                await self.invalid_message('Write a message before sending.')
                return
            if len(content) > 2000:
                await self.invalid_message('Messages must contain at most 2000 characters.')
                return

            message = await self.save_message(content)

            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'chat_message',
                    'message_id': message.id,
                    'content': message.content,
                    'sender_email': self.user.email,
                    'sender_id': self.user.id,
                    'timestamp': message.created_at.strftime('%H:%M'),
                }
            )

        elif message_type == 'typing':
            if not isinstance(data.get('is_typing', False), bool):
                await self.invalid_message('Typing status must be true or false.')
                return
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'typing_indicator',
                    'sender_id': self.user.id,
                    'sender_email': self.user.email,
                    'is_typing': data.get('is_typing', False),
                }
            )
        else:
            await self.invalid_message('Unknown chat message type.')

    async def invalid_message(self, detail):
        # Reject a bad frame without crashing the consumer or losing the socket.
        await self.send(text_data=json.dumps({'type': 'error', 'message': detail}))

    async def chat_message(self, event):
        await self.send(text_data=json.dumps({
            'type': 'chat_message',
            'message_id': event['message_id'],
            'content': event['content'],
            'sender_email': event['sender_email'],
            'sender_id': event['sender_id'],
            'timestamp': event['timestamp'],
        }))

    async def typing_indicator(self, event):
        if event['sender_id'] != self.user.id:
            await self.send(text_data=json.dumps({
                'type': 'typing',
                'sender_email': event['sender_email'],
                'is_typing': event['is_typing'],
            }))

    @database_sync_to_async
    def check_participant(self):
        return Conversation.objects.filter(
            id=self.conversation_id,
            participants=self.user
        ).exists()

    @database_sync_to_async
    def save_message(self, content):
        conversation = Conversation.objects.get(id=self.conversation_id)
        return Message.objects.create(
            conversation=conversation,
            sender=self.user,
            content=content,
        )
