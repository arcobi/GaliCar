import json
from channels.consumer import AsyncConsumer
from channels.db import database_sync_to_async
from django.utils import timezone

from .models import Chat, Messaggio
from profilo.models import Studente, Notification


class ChatConsumer(AsyncConsumer):
    async def websocket_connect(self, event):
        chat_id = await self.get_chat_id(self.scope["user"], self.scope["url_route"]["kwargs"]["id"])
        if chat_id is None:
            await self.send({
                "type": "websocket.close",
                "code": 4404,
            })
            return
        self.chat_id = chat_id
        self.group_name = "chat_%s" % chat_id
        await self.channel_layer.group_add(
            self.group_name,
            self.channel_name
        )
        await self.send({
            "type": "websocket.accept"
        })

    async def websocket_receive(self, event):
        user = self.scope["user"]
        message_text = json.loads(event["text"]).get("message_text", "").strip()
        if not message_text:
            return
        message = await self.add_message(self.chat_id, user, message_text[:140])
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

    async def websocket_disconnect(self, event):
        if hasattr(self, "group_name"):
            await self.channel_layer.group_discard(
                self.group_name,
                self.channel_name
            )

    @database_sync_to_async
    def get_json_response(self, message):
        return json.dumps({
            "text": message.testo,
            "sent_by": message.studente.utente.username,
            "date": timezone.localtime(message.data).strftime("%H:%M:%S"),
        })

    @database_sync_to_async
    def add_message(self, chat_id, sender, text):
        chat_obj = Chat.objects.select_related("studente_1", "studente_2").get(id=chat_id)
        sender_obj = Studente.objects.get(utente=sender)
        messaggio = Messaggio.objects.create(
            indice=chat_obj.get_next_index(),
            testo=text,
            studente=sender_obj,
            chat=chat_obj,
        )
        recipient = chat_obj.studente_1 if sender_obj == chat_obj.studente_2 else chat_obj.studente_2
        Notification.objects.create(
            text="Nuovo messaggio da %s" % sender.username,
            redirect_url="/chat/%d" % sender_obj.id,
            user=recipient,
        )
        return messaggio

    @database_sync_to_async
    def get_chat_id(self, user, other_id):
        studente1 = Studente.objects.filter(utente=user).first()
        studente2 = Studente.objects.filter(id=other_id).first()
        if not studente1 or not studente2 or studente1 == studente2:
            return None
        return Chat.get_or_create_between(studente1, studente2).id
