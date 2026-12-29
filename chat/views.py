from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View
from django.views.generic.list import ListView

from profilo.models import Studente
from .models import Chat, Messaggio


class ListaChat(ListView):
    model = Chat
    template_name = "chat.html"

    def get_queryset(self):
        studente = Studente.objects.get(utente=self.request.user)
        return Chat.objects.filter(
            Q(studente_1=studente) | Q(studente_2=studente)
        ).select_related("studente_1__utente", "studente_2__utente")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["student"] = Studente.objects.get(utente=self.request.user)
        return context


class ChatView(View):
    def get(self, request, id):
        studente1 = Studente.objects.get(utente=request.user)
        studente2 = get_object_or_404(Studente.objects.exclude(id=studente1.id), id=id)
        chat = Chat.get_or_create_between(studente1, studente2)
        Messaggio.objects.filter(chat=chat, studente=studente2, visto=False).update(visto=True)
        messaggi = list(Messaggio.objects.filter(chat=chat).select_related("studente__utente").order_by("-indice")[:40])
        messaggi.reverse()
        return render(request, "chat_singola.html", {
            "chat": chat,
            "messaggi": messaggi,
            "studente": studente1,
            "pfp": studente2.foto_profilo,
        })
