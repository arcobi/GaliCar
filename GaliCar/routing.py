from channels.auth import AuthMiddlewareStack
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.security.websocket import AllowedHostsOriginValidator
from django.core.asgi import get_asgi_application
from django.urls import path

from chat.consumers import ChatConsumer


class WebSocketLoginRequiredMiddleware:
    def __init__(self, inner):
        self.inner = inner

    async def __call__(self, scope, receive, send):
        user = scope.get("user")
        if not user or not user.is_authenticated:
            await receive()
            await send({"type": "websocket.close", "code": 4401})
            return
        return await self.inner(scope, receive, send)


application = ProtocolTypeRouter({
    'http': get_asgi_application(),
    'websocket': AllowedHostsOriginValidator(
        AuthMiddlewareStack(
            WebSocketLoginRequiredMiddleware(
                URLRouter([
                    path("chat/<int:id>", ChatConsumer.as_asgi()),
                ])
            )
        )
    ),
})
