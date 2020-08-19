from django.urls import path

from . import views

urlpatterns = [
    path("chat", views.ListaChat.as_view()),
    path("chat/<int:id>", views.ChatView.as_view()),
]
