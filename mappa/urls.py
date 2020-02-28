from django.urls import path

from .views import *

urlpatterns = [
    path('aggiungi/posizione', AggiungiPosizione.as_view()),
]
