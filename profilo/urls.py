from django.urls import path

from .views import *

urlpatterns = [
    path('profilo/<int:pk>', Profilo.as_view()),
]
