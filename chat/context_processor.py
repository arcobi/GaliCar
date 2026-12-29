from django.db.models import Q

from profilo.models import Studente
from .models import Messaggio


def notification_count(request):
    if not request.user.is_authenticated:
        return {"notification_count": 0}
    studente = Studente.objects.filter(utente=request.user).first()
    if not studente:
        return {"notification_count": 0}
    count = Messaggio.objects.filter(
        Q(chat__studente_1=studente) | Q(chat__studente_2=studente),
        visto=False,
    ).exclude(studente=studente).count()
    return {"notification_count": count}
