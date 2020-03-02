from mappa.models import *
from django import template


register = template.Library()

@register.filter
def convert_number(format_string):
    return str(format_string).replace(",", ".")

@register.filter
def reduce(format_string):
    string = str(format_string)
    if len(string) > 25:
        return string[0:22] + "..."
    return string
