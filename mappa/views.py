from decimal import Decimal, InvalidOperation
import datetime
import math

from django.db.models import Q
from django.shortcuts import render, redirect
from django.views import View
from django.views.generic.edit import DeleteView
from django.views.generic.list import ListView

from profilo.models import Studente
from .models import Posizione, Tragitto
from .forms import CreaTragittoForm, CercaPassaggioForm


class AggiungiPosizione(View):
    def get(self, request):
        return render(request, "aggiungi_posizione.html", {"next": request.GET.get("next", "")})

    def post(self, request):
        try:
            lat = Decimal(request.POST.get("lat", ""))
            lon = Decimal(request.POST.get("lon", ""))
        except InvalidOperation:
            return render(request, "aggiungi_posizione.html", {"next": request.POST.get("next", "")})
        nome = request.POST.get("name", "").strip()[:200]
        if not nome:
            return render(request, "aggiungi_posizione.html", {"next": request.POST.get("next", "")})
        studente = Studente.objects.get(utente=request.user)
        Posizione.objects.create(studente=studente, lat=lat, lon=lon, nome=nome)
        next_url = request.POST.get("next", "")
        if next_url.startswith("/") and not next_url.startswith("//"):
            return redirect(next_url)
        return redirect("/posizioni")


class AggiungiTragitto(View):
    def get(self, request):
        form = CreaTragittoForm(studente=Studente.objects.get(utente=request.user))
        return render(request, "aggiungi_tragitto.html", {"form": form})

    def post(self, request):
        studente = Studente.objects.get(utente=request.user)
        form = CreaTragittoForm(studente, request.POST)
        if form.is_valid():
            tragitto = form.save(commit=False)
            tragitto.studente = studente
            tragitto.save()
            form.save_m2m()
            return redirect("/tragitti")
        return render(request, "aggiungi_tragitto.html", {"form": form})


class ListaPosizioni(ListView):
    model = Posizione
    template_name = "posizioni.html"

    def get_queryset(self):
        return Posizione.objects.filter(studente=Studente.objects.get(utente=self.request.user))


class ListaTragitti(ListView):
    model = Tragitto
    template_name = "tragitti.html"

    def get_queryset(self):
        return Tragitto.objects.filter(
            studente=Studente.objects.get(utente=self.request.user)
        ).select_related("partenza", "arrivo")


class EliminaPosizione(DeleteView):
    model = Posizione
    template_name = "elimina_posizione.html"
    success_url = "/posizioni"

    def get_queryset(self):
        return Posizione.objects.filter(studente=Studente.objects.get(utente=self.request.user))


class EliminaTragitto(DeleteView):
    model = Tragitto
    template_name = "elimina_tragitto.html"
    success_url = "/tragitti"

    def get_queryset(self):
        return Tragitto.objects.filter(studente=Studente.objects.get(utente=self.request.user))


class Mappa(View):
    def get(self, request):
        today = datetime.date.today()
        tragitti = Tragitto.objects.filter(
            Q(data=today) | Q(giorni__indice=today.weekday() + 1)
        ).select_related("studente", "partenza", "arrivo").distinct()
        if not tragitti.exists():
            return redirect("/cerca")
        return render(request, "mappa.html", {"tragitti": tragitti, "today": True})


def distanza(x1, y1, x2, y2):
    return math.sqrt((x1 - x2) ** 2 + (y1 - y2) ** 2)


def e_contenuto(x, y, pa_x, pa_y, ar_x, ar_y, delta):
    # km per grado a ~42 gradi di latitudine
    lat_constant = 111.073
    lon_constant = 82.851
    pa_x_km, pa_y_km = float(pa_x) * lat_constant, float(pa_y) * lon_constant
    ar_x_km, ar_y_km = float(ar_x) * lat_constant, float(ar_y) * lon_constant
    x_km, y_km = float(x) * lat_constant, float(y) * lon_constant
    detour = distanza(x_km, y_km, pa_x_km, pa_y_km) + distanza(x_km, y_km, ar_x_km, ar_y_km)
    direct = distanza(ar_x_km, ar_y_km, pa_x_km, pa_y_km)
    return detour <= direct + float(delta)


class Cerca(View):
    def get(self, request):
        return render(request, "cerca.html", {"form": CercaPassaggioForm(Studente.objects.get(utente=request.user))})

    def post(self, request):
        studente = Studente.objects.get(utente=request.user)
        form = CercaPassaggioForm(studente, request.POST)
        if not form.is_valid():
            return render(request, "cerca.html", {"form": form})
        cleaned_data = form.cleaned_data
        tragitti = Tragitto.objects.select_related("studente", "partenza", "arrivo").all()
        if cleaned_data.get("data"):
            d = cleaned_data["data"]
            tragitti = tragitti.filter(
                Q(data=d) | Q(giorni__indice=d.weekday() + 1)
            ).distinct()
        if cleaned_data.get("ora"):
            delta_min = cleaned_data.get("delta_minuti") or 0
            base = datetime.datetime.combine(datetime.date(2000, 1, 2), cleaned_data["ora"])
            start_dt = base - datetime.timedelta(minutes=delta_min)
            end_dt = base + datetime.timedelta(minutes=delta_min)
            low = datetime.time.min if start_dt.date() < base.date() else start_dt.time()
            high = datetime.time.max if end_dt.date() > base.date() else end_dt.time()
            tragitti = tragitti.filter(orario_partenza__gte=low, orario_partenza__lte=high)
        delta_km = cleaned_data.get("delta_kilometri") or 0
        risultati = list(tragitti)
        for chiave in ("partenza", "arrivo"):
            punto = cleaned_data.get(chiave)
            if punto:
                risultati = [
                    t for t in risultati
                    if e_contenuto(
                        punto.lat, punto.lon,
                        t.partenza.lat, t.partenza.lon,
                        t.arrivo.lat, t.arrivo.lon,
                        delta_km,
                    )
                ]
        return render(request, "mappa.html", {"tragitti": risultati})
