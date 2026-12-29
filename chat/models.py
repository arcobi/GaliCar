from django.db import models
from django.db.models import Q
from profilo.models import Studente


class Chat(models.Model):
    studente_1 = models.ForeignKey(Studente, on_delete=models.CASCADE, related_name="studente_1")
    studente_2 = models.ForeignKey(Studente, on_delete=models.CASCADE, related_name="studente_2")
    blocked = models.BooleanField(default=False)

    @classmethod
    def get_or_create_between(cls, studente_1, studente_2):
        chat = cls.objects.filter(
            Q(studente_1=studente_1, studente_2=studente_2) |
            Q(studente_1=studente_2, studente_2=studente_1)
        ).first()
        if chat is None:
            chat = cls.objects.create(studente_1=studente_1, studente_2=studente_2)
        return chat

    def get_next_index(self):
        last = self.messaggio_set.order_by("-indice").first()
        return last.indice + 1 if last else 1


class Messaggio(models.Model):
    indice = models.IntegerField()
    testo = models.CharField(max_length=140)
    studente = models.ForeignKey(Studente, on_delete=models.CASCADE)
    data = models.DateTimeField(auto_now_add=True)
    chat = models.ForeignKey(Chat, on_delete=models.CASCADE)

    visto = models.BooleanField(default=False)
