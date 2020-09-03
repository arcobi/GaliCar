import asyncio
import json
from django.contrib.auth import get_user_model 
from channels.consumer import AsyncConsumer 
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async

from .models import *
from profilo.models import Studente


class ChatConsumer(AsyncConsumer):
    async def websocket_connect(self, event):
        chat_id = self.scope["url_route"]["kwargs"]["id"]
        group_name = "game_%s" % chat_id
        await self.channel_layer.group_add(
            group_name,
            self.channel_name
        )
        await self.send({
            "type": "websocket.accept"
        })


    async def websocket_receive(self, event):
        print(event)
        pass

    async def websocket_disconnect(self, event):
        pass

    
