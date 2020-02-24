from django.conf import settings
from django.shortcuts import redirect

from profilo.models import Studente


EXEMPTS_URLS = [settings.LOGIN_URL]

if hasattr(settings, 'LOGIN_EXEMPT_URLS'):
    EXEMPTS_URLS += settings.LOGIN_EXEMPT_URLS

class LoginRequiredMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        return response

    def process_view(self, request, view_func, view_args, view_kwargs):
        assert hasattr(request, 'user')
        if not request.user.is_authenticated:
            path = request.path_info
            if path not in EXEMPTS_URLS:
                return redirect(settings.LOGIN_URL)
        return None


class StudenteExistsMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        return response

    def process_view(self, request, view_func, view_args, view_kwargs):
        assert hasattr(request, 'user')
        if not request.user.is_authenticated:
            return None
        if Studente.objects.filter(utente=request.user).count() == 0:
            studente = Studente.objects.create(
                                               utente=request.user,
                                               nome=request.user.first_name,
                                               cognome=request.user.last_name,
                                               classe=1,
                                               sezione="A")
            return redirect('/accounts/registration/{}'.format(studente.id))
        studente = Studente.objects.get(utente=request.user)
        if studente.primo_accesso == False and "accounts/registration" not in request.path_info:
            return redirect('/accounts/registration/{}'.format(studente.id))
        return None
