from django.urls import path

from .views import *

urlpatterns = [
    path('aggiungi/posizione', AggiungiPosizione.as_view()),
    path('aggiungi/tragitto', AggiungiTragitto.as_view()),
    path('posizioni', ListaPosizioni.as_view()),
    path('tragitti', ListaTragitti.as_view()),
    path('elimina/posizione/<int:pk>', EliminaPosizione.as_view()),
    path('elimina/tragitto/<int:pk>', EliminaTragitto.as_view()),
    path('mappa', Mappa.as_view()),
    path('cerca', Cerca.as_view()),
]
