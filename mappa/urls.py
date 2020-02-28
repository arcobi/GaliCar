from django.urls import path

from .views import *

urlpatterns = [
    path('aggiungi/posizione', AggiungiPosizione.as_view()),
    path('posizioni', ListaPosizioni.as_view()),
    path('elimina/posizione/<int:pk>', EliminaPosizione.as_view()),
]
