from channels.routing import ProtocolTypeRouter, URLRouter 
from django.conf.urls import url
from channels.auth import AuthMiddlewareStack 
from channels.security.websocket import AllowedHostsOriginValidator, OriginValidator

from django.urls import path

from chat.consumers import ChatConsumer

application = ProtocolTypeRouter({
    'websocket': AllowedHostsOriginValidator(
        AuthMiddlewareStack(
            URLRouter(
                [
                    path("chat/<int:id>", ChatConsumer),
                ]
            )
        )
    )
})