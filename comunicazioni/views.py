from django.shortcuts import render
from django.views import View

from profilo.models import Notification, Studente


class Home(View):
    def get(self, request):
        studente = Studente.objects.get(utente=request.user)
        notifiche = Notification.objects.filter(user=studente, seen=False)
        return render(request, "home.html", {
            "studente": studente,
            "notifiche": notifiche,
            "conferma_mail": studente.email_confermata,
        })
