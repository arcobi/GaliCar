from django.db import models
from profilo.models import Studente

class Chat(models.Model):
    studente_1 = models.ForeignKey(Studente, on_delete=models.CASCADE, related_name="studente_1")
    studente_2 = models.ForeignKey(Studente, on_delete=models.CASCADE, related_name="studente_2")
    blocked = models.BooleanField(default=False)

class Messaggio(models.Model):
    indice = models.IntegerField()
    testo = models.CharField(max_length=140)
    studente = models.ForeignKey(Studente, on_delete=models.CASCADE)
    data = models.DateTimeField(auto_now_add=True)
    chat = models.ForeignKey(Chat, on_delete=models.CASCADE)
