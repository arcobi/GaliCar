from .models import *

from django.shortcuts import render, redirect
from django.http import JsonResponse, HttpResponse, HttpResponseNotFound
from django.core.mail import EmailMessage, send_mail, EmailMultiAlternatives

from django.views import View
from django.views.generic.edit import FormView, CreateView, DeleteView, UpdateView
from django.views.generic.list import ListView
from django.views.generic.detail import DetailView
from django.core.paginator import Paginator

from django import forms
from django.forms.models import modelform_factory
from .forms import *

from datetime import datetime, timedelta
from random import choice
import string

from django.http import HttpResponseForbidden

## TODO:
#  implementa visualizzazione profilo (proprio e altruo)
#  implementa cambiamento di impostazioni
#  implementa richieste di contatto
#  models: studente, richieste di contatto
#  send mail

class ModelFormWidgetMixin(object):
    def get_form_class(self):
        return modelform_factory(self.model, fields=self.fields, widgets=self.widgets)

class ProprioProfilo(View):
    def get(self, request):
        studente = Studente.objects.get(utente=request.user)
        return render(request, "profilo.html", {"object": studente})

class Profilo(DetailView):
    template_name = "profilo.html"
    model = Studente
    def get_context_data(self, **kwargs):
        context = super(Profilo, self).get_context_data(**kwargs)
        context["studente"] = Studente.objects.get(utente=self.request.user)
        return context

class PrimoAccesso(ModelFormWidgetMixin, UpdateView):
    model = Studente
    fields = ['nome', 'cognome', 'eta', 'classe', 'sezione', 'email']
    template_name = "registration/register.html"
    widgets = {
        "nome": forms.TextInput(attrs={'placeholder': 'nome', 'class': 'uk-input uk-form-width-large'}),
        "cognome": forms.TextInput(attrs={'placeholder': 'cognome', 'class': 'uk-input uk-form-width-large'}),
        "eta": forms.NumberInput(attrs={'placeholder': 'età', 'class': 'uk-input uk-form-width-medium'}),
        "classe": forms.NumberInput(attrs={'placeholder': 'classe', 'class': 'uk-input uk-form-width-medium'}),
        "sezione": forms.TextInput(attrs={'placeholder': 'sezione', 'class': 'uk-input uk-form-width-medium'}),
        "email": forms.EmailInput(attrs={'placeholder': 'email', 'class': 'uk-input'}),
    }
    def form_valid(self, form):
        self.object.primo_accesso = True
        studente = Studente.objects.get(utente=self.request.user)
        if not studente.id == self.kwargs['pk']:
            return HttpResponseForbidden()
        self.object.save()
        codice =  "".join(choice(string.ascii_letters) for x in range(8)).capitalize()
        VerificaEmail.objects.create(studente=studente, codice=codice)
        #SEND MAIL
        return redirect("/conferma/email")

class ConfermaEmail(FormView):
    form_class = VerificaEmailForm
    success_url = '/?message=email_success'
    template_name = "registration/confermamail.html"
    def form_valid(self, form):
        codice = form.cleaned_data["codice"]
        studente = Studente.objects.get(utente=self.request.user)
        dt = datetime.now()
        if VerificaEmail.objects.filter(studente=studente, data__range=(dt-timedelta(minutes=15), dt), codice__iexact=codice).count() > 0:
            studente.email_confermata = True
            studente.save()
            return super().form_valid(form)
        form.add_error("codice", "Codice errato o scaduto")
        return super(ConfermaEmail, self).form_invalid(form)

class NuovaFotoProfilo(UpdateView):
    model = Studente
    fields = ["foto_profilo"]
    success_url = "/profilo"
    template_name = "foto_profilo.html"

    def get_context_data(self, **kwargs):
        context = super(UpdateView, self).get_context_data(**kwargs)
        context["studente"] = Studente.objects.get(utente=self.request.user)
        return context
