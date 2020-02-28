from django.shortcuts import render, redirect
from decimal import Decimal
from profilo.models import Studente
from .models import *
## TODO:
#  models: tragitto
#  implementa displaying della mappa
#  implementa cerca per un tragitto
#  implementa cerca per una zona
#  implementa filter per certi parametri
#  templates: mappa, cerca
from django.views import View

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
