from profilo.models import Studente
from .models import Messaggio, Chat
from django.db.models import Q

def notification_count(request):
    if request.user.is_authenticated:
        studente = Studente.objects.get(utente=request.user)
        chats = Chat.objects.filter(Q(studente_1=studente) | Q(studente_2=studente))
        messaggi = 0
        for chat in chats:
            if studente == chat.studente_1:
                messaggi = Messaggio.objects.filter(chat=chat, studente=chat.studente_2, visto=False).count()
            elif studente == chat.studente_2:
                messaggi == Messaggio.objects.filter(chat=chat, studente=chat.studente_1, visto=False).count()
        return {"notification_count": messaggi}
    return {"notification_count": 0}
