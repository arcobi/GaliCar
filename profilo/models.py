from django.db import models

from django.contrib.auth.models import User
from django.core.validators import MaxValueValidator, MinValueValidator


class Studente(models.Model):
    utente = models.ForeignKey('auth.User', on_delete=models.CASCADE)
    nome = models.CharField(max_length=100)
    cognome = models.CharField(max_length=100, blank=True)

    eta = models.IntegerField(validators=[MaxValueValidator(20), MinValueValidator(12)], null=True)
    classe = models.IntegerField(validators=[MaxValueValidator(5), MinValueValidator(1)])
    sezione = models.CharField(max_length=1)
    email = models.EmailField(null=True)

    amici = models.ManyToManyField('Studente')

    primo_accesso = models.BooleanField(default=False)
    email_confermata = models.BooleanField(default=False)

    foto_profilo = models.ImageField(null=True, blank=True, upload_to="foto_profilo", default="default.png")

     #notifiche

class Impostazioni(models.Model):
    studente = models.ForeignKey(Studente, on_delete=models.CASCADE)

    mostra_eta = models.BooleanField(default=True)
    mostra_nome = models.BooleanField(default=True)
    mostra_mezzo = models.BooleanField(default=True)

    letto_privacy = models.BooleanField(default=False)
    cambiato_password = models.BooleanField(default=False)

class VerificaEmail(models.Model):
    studente = models.ForeignKey(Studente, on_delete=models.CASCADE)
    data = models.DateTimeField(auto_now_add=True)
    codice = models.CharField(max_length=8)


class Notification(models.Model):
    text = models.CharField(max_length=200)
    user = models.ForeignKey(Studente, on_delete=models.CASCADE)
    date = models.DateTimeField(auto_now_add=True)
    
    redirect_url = models.CharField(max_length=100)
    seen = models.BooleanField(default=False)

    def __str__(self):
        return "%s (%s)" % (self.text, self.user)



