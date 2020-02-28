from django import forms

from .models import Tragitto, Posizione, Giorno

class CreaTragittoForm(forms.ModelForm):
    class Meta:
        model = Tragitto
        fields = ["partenza", "arrivo", "capienza", "orario_partenza", "orario_arrivo", "giorni", "si_ripete", "data"]
        widgets = {
                   "giorni": forms.CheckboxSelectMultiple(),
        }

    def __init__(self, studente, *args, **kwargs):
        super(CreaTragittoForm, self).__init__(*args, **kwargs)
        posizioni = Posizione.objects.filter(studente=studente)
        self.fields["partenza"].query_set = posizioni
        self.fields["arrivo"].query_set = posizioni
