from django.urls import path

from .views import *

urlpatterns = [
    path('aggiungi_posizione', AggiungiPosizione.as_view()),
]
