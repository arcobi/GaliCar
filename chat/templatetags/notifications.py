from django import template

from profilo.models import Studente
from chat.models import Chat, Messaggio

from django.utils.html import format_html_join

register = template.Library()

def get_notification_count(context, studente, chat):
    messaggi = 0
    if chat.studente_1 == studente:
        messaggi = Messaggio.objects.filter(chat=chat, studente=chat.studente_2, visto=False).count()
    if chat.studente_2 == studente:
        messaggi = Messaggio.objects.filter(chat=chat, studente=studente, visto=False).count()
    if messaggi >  0:
        return format_html_join("\n", "<span class=\"uk-badge\">{}</span>", str(messaggi))
    else:
        return ""

register.simple_tag(get_notification_count, "get_notification_count")