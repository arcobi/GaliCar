from django.urls import path

from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import views as auth_views
from django.contrib.auth.decorators import login_required

from .views import *

urlpatterns = [
    path('profilo/<int:pk>', Profilo.as_view()),
    path('accounts/login/', auth_views.LoginView.as_view()),
    path('accounts/logout', auth_views.LogoutView.as_view()),
    path('accounts/registration/<int:pk>', PrimoAccesso.as_view()),
    path('conferma/email', ConfermaEmail.as_view()),
]
