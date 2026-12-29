from django.urls import path
from django.contrib.auth import views as auth_views
from django.views.decorators.http import require_POST

from .views import (
    ConfermaEmail,
    NuovaFotoProfilo,
    PrimoAccesso,
    Profilo,
    ProprioProfilo,
)

urlpatterns = [
    path('profilo/<int:pk>', Profilo.as_view()),
    path('profilo', ProprioProfilo.as_view()),
    path('accounts/login/', auth_views.LoginView.as_view()),
    path('accounts/logout', require_POST(auth_views.LogoutView.as_view())),
    path('accounts/registration/<int:pk>', PrimoAccesso.as_view()),
    path('conferma/email', ConfermaEmail.as_view()),
    path('accounts/password_change', auth_views.PasswordChangeView.as_view(template_name='registration/cambia_password.html')),
    path('accounts/password_change_done', auth_views.PasswordChangeDoneView.as_view(template_name='registration/password_change_done.html')),
    path('aggiungi/foto_profilo/<int:pk>', NuovaFotoProfilo.as_view()),
]
