from .models import *

from django.shortcuts import render, redirect
from django.http import JsonResponse, HttpResponse, HttpResponseNotFound
from django.core.mail import EmailMessage, send_mail, EmailMultiAlternatives

from django.views import View
from django.views.generic.edit import FormView, CreateView, DeleteView, UpdateView
from django.views.generic.list import ListView
from django.views.generic.detail import DetailView
from django.core.paginator import Paginator


## TODO:
#  implementa visualizzazione profilo (proprio e altruo)
#  implementa cambiamento di impostazioni
#  implementa richieste di contatto
#  models: studente, richieste di contatto

class Profilo(DetailView):
    model = Studente
    template_name = "profilo.html"
    def get_context_data(self, **kwargs):
        context = super(Profilo, self).get_context_data(**kwargs)
        context["studente"] = Studente.objects.get(utente=self.request.user)
        return context

class PrimoAccesso(UpdateView):
    model = Studente
    fields = ['nome', 'cognome', 'eta', 'classe', 'sezione', 'email']
    template_name = "registration/register.html"
