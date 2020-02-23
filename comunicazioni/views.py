from django.shortcuts import render, redirect

from django.views import View
from django.views.generic.edit import FormView, CreateView, DeleteView, UpdateView

from profilo.models import *

## TODO:
#  modelli: changelog, comunicazioni, notifiche
#  views: implementa notifiche
#  templates: scheda sviluppatori, home
#
#
#

class Home(View):
    def get(self, request):
        return render(request, "home.html", {"studente": Studente.objects.get(utente=self.request.user)})
