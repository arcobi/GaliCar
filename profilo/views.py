from datetime import timedelta
from random import choice
import string

from django import forms
from django.conf import settings
from django.core.mail import send_mail
from django.forms.models import modelform_factory
from django.shortcuts import render, redirect
from django.utils import timezone
from django.views import View
from django.views.generic.detail import DetailView
from django.views.generic.edit import FormView, UpdateView

from .forms import VerificaEmailForm
from .models import Studente, VerificaEmail


class ModelFormWidgetMixin:
    def get_form_class(self):
        return modelform_factory(self.model, fields=self.fields, widgets=self.widgets)


class ProprioProfilo(View):
    def get(self, request):
        studente = Studente.objects.get(utente=request.user)
        return render(request, "profilo.html", {"object": studente, "proprio_profilo": True})


class Profilo(DetailView):
    template_name = "profilo.html"
    model = Studente

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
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

    def get_queryset(self):
        return Studente.objects.filter(utente=self.request.user)

    def form_valid(self, form):
        self.object = form.save(commit=False)
        self.object.primo_accesso = True
        self.object.save()
        codice = "".join(choice(string.ascii_letters) for _ in range(8)).capitalize()
        VerificaEmail.objects.create(studente=self.object, codice=codice)
        if self.object.email:
            send_mail(
                "Conferma email GaliCar",
                "Il tuo codice di conferma: %s" % codice,
                settings.DEFAULT_FROM_EMAIL,
                [self.object.email],
                fail_silently=True,
            )
        return redirect("/conferma/email")


class ConfermaEmail(FormView):
    form_class = VerificaEmailForm
    success_url = '/?message=email_success'
    template_name = "registration/confermamail.html"

    def form_valid(self, form):
        codice = form.cleaned_data["codice"]
        studente = Studente.objects.get(utente=self.request.user)
        dt = timezone.now()
        if VerificaEmail.objects.filter(
            studente=studente,
            data__range=(dt - timedelta(minutes=15), dt),
            codice__iexact=codice,
        ).exists():
            studente.email_confermata = True
            studente.save()
            return super().form_valid(form)
        form.add_error("codice", "Codice errato o scaduto")
        return super().form_invalid(form)


class NuovaFotoProfilo(UpdateView):
    model = Studente
    fields = ["foto_profilo"]
    success_url = "/profilo"
    template_name = "foto_profilo.html"

    def get_queryset(self):
        return Studente.objects.filter(utente=self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["studente"] = self.object
        return context
