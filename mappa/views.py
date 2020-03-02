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
        next = request.GET.get("next")
        if request.GET.get("lat") and request.GET.get("lon"):
            lat, lon = Decimal(request.GET.get("lat")), Decimal(request.GET.get("lon"))
            studente = Studente.objects.get(utente=request.user)
            nome = request.GET.get("name")
            Posizione.objects.create(studente=studente, lat=lat, lon=lon, nome=nome)
            return redirect(next) if next else redirect('/posizioni')
        return render(request, "aggiungi_posizione.html", {"next": next})

#implementa next
class AggiungiTragitto(View):
    def get(self, request):
        form = CreaTragittoForm(studente=Studente.objects.get(utente=request.user))
        return render(request, "aggiungi_tragitto.html", {"form": form})
    def post(self, request):
        studente = Studente.objects.get(utente=request.user)
        form = CreaTragittoForm(studente, request.POST)
        if form.is_valid():
            cleaned_data = form.cleaned_data
            tragitto = form.save(commit=False)
            tragitto.studente = studente
            tragitto.save()
            return redirect("/tragitti")
        return render(request, "aggiungi_tragitto.html", {"form": form})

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

class EliminaTragitto(DeleteView):
    model = Tragitto
    template_name = "elimina_tragitto.html"
    success_url = "/tragitti"

class Mappa(View):
    def get(self, request):
        tragitti = Tragitto.objects.all()
        if tragitti.count() == 0:
            return redirect("/cerca")
        return render(request, "mappa.html", {"tragitti": tragitti})
