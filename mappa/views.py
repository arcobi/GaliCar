from decimal import Decimal

from profilo.models import Studente
from .models import *
from .forms import CreaTragittoForm

from django.shortcuts import render, redirect
from django.views.generic.list import ListView
from django.views import View
from django.views.generic.edit import FormView, CreateView, DeleteView, UpdateView

class AggiungiPosizione(View):
    def get(self, request):
        if request.GET.get("lat") and request.GET.get("lon"):
            lat, lon = Decimal(request.GET.get("lat")), Decimal(request.GET.get("lon"))
            studente = Studente.objects.get(utente=request.user)
            nome = request.GET.get("name")
            Posizione.objects.create(studente=studente, lat=lat, lon=lon, nome=nome)
            if request.GET.get("next"):
                return redirect(request.GET.get("next"))
            #cambia a lista posizioni
            return redirect('/profilo/{}?message=aggiunta_posizione'.format(studente.id))
        return render(request, "aggiungi_posizione.html")

class ListaPosizioni(ListView):
    model = Posizione
    template_name = "posizioni.html"
    def get_queryset(self):
        qs = super().get_queryset()
        return qs.filter(studente=Studente.objects.get(utente=self.request.user))

class ListaTragitti(ListView):
    model = Tragitto
    template_name = "tragitti.html"
    def get_queryset(self):
        qs = super().get_queryset()
        return qs.filter(studente=Studente.objects.get(utente=self.request.user))

class EliminaPosizione(DeleteView):
    model = Posizione
    template_name = "elimina_posizione.html"
    success_url = "/posizioni"

class AggiungiTragitto(View):
    def get(self, request):
        form = CreaTragittoForm(studente=Studente.objects.get(utente=request.user))
        return render(request, "aggiungi_tragitto.html", {"form": form})

class EliminaTragitto(DeleteView):
    model = Tragitto
    template_name = "elimina_tragitto.html"
    success_url = "/tragitti"
