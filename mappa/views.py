from django.shortcuts import render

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
        return render(request, "aggiungi_posizione.html")
