import asyncio
import json
from django.contrib.auth import get_user_model 
from channels.consumer import AsyncConsumer 
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async

from django.contrib.auth.models import User

from .models import Chat, Messaggio
from profilo.models import Studente, Notification


class ChatConsumer(AsyncConsumer):
    async def websocket_connect(self, event):
        chat_id = await self.get_chat_id(self.scope["user"], self.scope["url_route"]["kwargs"]["id"])
        group_name = "game_%s" % chat_id
        self.group_name = group_name
        await self.channel_layer.group_add(
            group_name,
            self.channel_name
        )
        await self.send({
            "type": "websocket.accept"
        })


    async def websocket_receive(self, event):
        user = self.scope["user"]
        message_text = json.loads(event["text"])["message_text"]
        chat_id = await self.get_chat_id(user, self.scope["url_route"]["kwargs"]["id"])
        message = await self.add_message(chat_id, user, message_text, chat_id)
        json_response = await self.get_json_response(message)
        await self.channel_layer.group_send(
            self.group_name,
            {
                "type": "message",
                "text": json_response
            })

    async def message(self, event):
        await self.send({
            "type": "websocket.send",
            "text": event["text"]
        })

    @database_sync_to_async
    def get_json_response(self, message):
        json_response = json.dumps({
                                    "text": message.testo,
                                    "sent_by": message.studente.utente.username,
                                    "date": str(message.data.time())
                                    })
        return json_response
    @database_sync_to_async
    def add_message(self, chat_id, sender, text, id):
        chat_obj = Chat.objects.get(id=chat_id)
        indice = chat_obj.get_next_index()
        sender_obj = Studente.objects.get(utente=sender),
        messaggio = Messaggio.objects.create(indice=indice, testo=text, studente=sender_obj, chat=chat_obj)
        notification_text = "Nuovo messaggio da %s" % sender
        notification_link = "/chat/%d" % id
        if sender_obj == chat_obj.studente_2:
            notification = Notification.objects.create(text=notification_text, redirect_url=notification_link, user=chat_obj.studente_1)
        if sender_obj == chat_obj.studente_1:
            notification = Notification.objects.create(text=notification_text, redirect_url=notification_link, user=chat_obj.studente_2)
        return messaggio

    @database_sync_to_async
    def get_chat_id(self, user, id):
        studente1 = Studente.objects.get(utente=user)
        studente2 = Studente.objects.get(id=id)
        chat = Chat.objects.filter(studente_1=studente1, studente_2=studente2)
        if chat.count() == 0:
            chat = Chat.objects.filter(studente_2=studente1, studente_1=studente2)
        return chat.first().id


    async def websocket_disconnect(self, event):
        pass

