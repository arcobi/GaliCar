from django.db import models

from django.contrib.auth.models import User
from django.core.validators import MaxValueValidator, MinValueValidator

#TODO:
#studente -> posizioni
#studente -> tragitti
#IMPOSTAZIONI


class Studente(models.Model):
    utente = models.ForeignKey('auth.User', on_delete=models.CASCADE)
    nome = models.CharField(max_length=100)
    cognome = models.CharField(max_length=100)

    eta = models.IntegerField(validators=[MaxValueValidator(20), MinValueValidator(12)], null=True)
    classe = models.IntegerField(validators=[MaxValueValidator(5), MinValueValidator(1)])
    sezione = models.CharField(max_length=1)

    amici = models.ManyToManyField('Studente')
