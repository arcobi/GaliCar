from decimal import Decimal
import datetime
import math

from profilo.models import Studente
from .models import *
from .forms import CreaTragittoForm, CercaPassaggioForm

from datetime import date

from itertools import chain

from django.shortcuts import render, redirect
from django.views.generic.list import ListView
from django.views import View
from django.views.generic.edit import FormView, CreateView, DeleteView, UpdateView

from django.http import HttpResponseForbidden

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

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        if self.object.studente == Studente.objects.get(utente=request.user):
            return super().post(request, *args, **kwargs)
        return HttpResponseForbidden()

class EliminaTragitto(DeleteView):
    model = Tragitto
    template_name = "elimina_tragitto.html"
    success_url = "/tragitti"

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        if self.object.studente == Studente.objects.get(utente=request.user):
            return super().post(request, *args, **kwargs)
        return HttpResponseForbidden()

class Mappa(View):
    def get(self, request):
        today = date.today()
        tragitti = Tragitto.objects.filter(orario_arrivo__year=today.year, orario_arrivo__month=today.month, orario_arrivo__day=today.day)
        if tragitti.count() == 0:
            return redirect("/cerca")
        return render(request, "mappa.html", {"tragitti": tragitti, "today": True})

def distanza(x1, y1, x2, y2):
    return math.sqrt((x1-x2)**2 + (y1-y2)**2)

def e_contenuto(x, y, pa_x, pa_y, ar_x, ar_y, delta):
    #per 42gradi di latitudine
    lat_constant = Decimal(111.073)
    lon_constant = Decimal(82.851)
    pa_x_km = pa_x / lat_constant
    ar_x_km = ar_x / lat_constant
    x_km = x / lat_constant
    pa_y_km = pa_y / lon_constant
    ar_y_km = ar_y / lon_constant
    y_km = y / lon_constant
    return distanza(x_km, y_km, pa_x_km, pa_y_km) + distanza(x_km, y_km, ar_x_km, ar_y_km) <= distanza(ar_x_km, ar_y_km, pa_x_km, pa_y_km) + delta + 3

class Cerca(View):
    def get(self, request):
        return render(request, "cerca.html", {"form": CercaPassaggioForm(Studente.objects.get(utente=request.user))})
    def post(self, request):
        studente = Studente.objects.get(utente=request.user)
        form = CercaPassaggioForm(studente, request.POST)
        tragitti = Tragitto.objects.all()
        if form.is_valid():
            cleaned_data = form.cleaned_data
            if cleaned_data["data"]:
                giorno_settimana = Giorno.objects.get(id=cleaned_data["data"].weekday()+1)
                tragitti = list(chain(tragitti.objects.filter(giorni=giorno_settimana), tragitti.filter(data=cleaned_data["data"])))
            if cleaned_data["ora"]:
                limite_inferiore = cleaned_data["data"]-cleaned_data["delta_minuti"]
                limite_superiore = cleaned_data["data"]+cleaned_data["delta_minuti"]
                tragitti = tragitti.filter(orario_partenza__lt=(limite_inferiore).time(), orario_partenza__gt=(limite_inferiore).time())
            if cleaned_data["partenza"]:
                punto = cleaned_data["partenza"]
                tragitti = [tragitto for tragitto in tragitti if e_contenuto(punto.lat, punto.lon, tragitto.partenza.lat, tragitto.partenza.lon, tragitto.arrivo.lat, tragitto.arrivo.lon, cleaned_data["delta_kilometri"])]
            if cleaned_data["arrivo"]:
                punto = cleaned_data["arrivo"]
                tragitti = [tragitto for tragitto in tragitti if e_contenuto(punto.lat, punto.lon, tragitto.partenza.lat, tragitto.partenza.lon, tragitto.arrivo.lat, tragitto.arrivo.lon, cleaned_data["delta_kilometri"])]
            return render(request, "mappa.html", {"tragitti": tragitti})
        return render(request, "cerca.html", {"form": form})
