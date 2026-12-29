from django import template
from django.utils.html import format_html

from chat.models import Messaggio

register = template.Library()


@register.simple_tag
def get_notification_count(studente, chat):
    count = Messaggio.objects.filter(chat=chat, visto=False).exclude(studente=studente).count()
    if count > 0:
        return format_html('<span class="uk-badge">{}</span>', count)
    return ""
