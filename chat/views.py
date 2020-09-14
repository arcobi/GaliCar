from profilo.models import Studente
from .models import *

from django.shortcuts import render, redirect
from django.views.generic.list import ListView
from django.views import View
from django.views.generic.edit import FormView, CreateView, DeleteView, UpdateView

from django.http import HttpResponseForbidden


from itertools import chain


class ListaChat(ListView):
    model = Chat
    template_name = "chat.html"
    def get_queryset(self):
        qs = super().get_queryset()
        studente = Studente.objects.get(utente=self.request.user)
        return list(chain(qs.filter(studente_1=studente), qs.filter(studente_2=studente)))

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["student"] = Studente.objects.get(utente=self.request.user)
        return context


class ChatView(View):
    def get(self, request, id):
        studente1 = Studente.objects.get(utente=self.request.user)
        studente2 = Studente.objects.get(id=id)
        if studente1 == studente2:
            return redirect("/")
        chat = Chat.objects.filter(studente_1=studente1, studente_2=studente2)
        if chat.count() == 0:
            chat = Chat.objects.filter(studente_2=studente1, studente_1=studente2)
        if chat.count() == 0:
            chat = Chat.objects.create(studente_1=studente1, studente_2=studente2)
        else:
            chat = chat.first()
        messaggi = Messaggio.objects.filter(chat=chat).order_by("indice")[:40]
        for messaggio in messaggi:
            if messaggio.visto is False and messaggio.studente == studente2:
                messaggio.visto = True
                messaggio.save()
        return render(request, "chat_singola.html", {"chat": chat, "messaggi": messaggi, "studente": Studente.objects.get(utente=self.request.user), "pfp": studente2.foto_profilo})
