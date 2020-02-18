from django.shortcuts import render

from django.views import View


## TODO:
#  modelli: changelog, comunicazioni, notifiche
#  views: implementa notifiche
#  templates: scheda sviluppatori, home
#
#
#

class Home(View):
    def get(self, request):
        return render(request, "home.html")
