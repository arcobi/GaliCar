from django.db import models

from profilo.models import Studente

class Posizione(models.Model):
    studente = models.ForeignKey(Studente, on_delete=models.CASCADE)
    lat = models.DecimalField(max_digits=9, decimal_places=7)
    lon = models.DecimalField(max_digits=9, decimal_places=7)
    nome = models.CharField(max_length=100)

class Tragitto(models.Model):
    partenza = models.ForeignKey(Posizione, on_delete=models.CASCADE, related_name="partenza")
    arrivo = models.ForeignKey(Posizione, on_delete=models.CASCADE, related_name="arrivo")
    #implemementa orario, giorni, zone attraversate
    capienza = models.IntegerField()
