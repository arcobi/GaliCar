from django.db import models

from profilo.models import Studente

import datetime

class Giorno(models.Model):
    nome = models.CharField(max_length=30)
    indice = models.IntegerField()

    def __str__(self):
        return self.nome


class Posizione(models.Model):
    studente = models.ForeignKey(Studente, on_delete=models.CASCADE)
    lat = models.DecimalField(max_digits=9, decimal_places=7)
    lon = models.DecimalField(max_digits=9, decimal_places=7)
    nome = models.CharField(max_length=200)

    def __str__(self):
        return self.nome

class Tragitto(models.Model):
    studente = models.ForeignKey(Studente, on_delete=models.CASCADE)
    partenza = models.ForeignKey(Posizione, on_delete=models.CASCADE, related_name="partenza")
    arrivo = models.ForeignKey(Posizione, on_delete=models.CASCADE, related_name="arrivo")
    capienza = models.IntegerField()
    orario_partenza = models.TimeField()
    orario_arrivo = models.TimeField()
    giorni = models.ManyToManyField(Giorno)
    si_ripete = models.BooleanField(default=False)
    data = models.DateField(null=True, blank=True)

    def __str__(self):
        return "{}-{} ({})".format(self.partenza.nome, self.arrivo.nome, self.orario_partenza)
