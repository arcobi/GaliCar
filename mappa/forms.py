from django import forms

from .models import Tragitto, Posizione, Giorno

years = ["2020", "2021"]

class CreaTragittoForm(forms.ModelForm):
    class Meta:
        model = Tragitto
        fields = ["partenza", "arrivo", "capienza", "orario_partenza", "orario_arrivo", "giorni", "si_ripete", "data"]
        widgets = {
                   "giorni": forms.CheckboxSelectMultiple(),
                   "partenza": forms.Select(attrs={"class": "uk-select"}),
                   "arrivo": forms.Select(attrs={"class": "uk-select"}),
                   "capienza": forms.NumberInput(attrs={"class": "uk-input"}),
                   "orario_partenza": forms.TimeInput(format="%H:%M", attrs={"class": "uk-input"}),
                   "orario_arrivo": forms.TimeInput(format="%H:%M", attrs={"class": "uk-input"}),
                   "si_ripete": forms.CheckboxInput(attrs={"class": "uk-checkbox"}),
                   "data": forms.SelectDateWidget(years=years, attrs={"class": "uk-select"})
        }

    def __init__(self, studente, *args, **kwargs):
        super(CreaTragittoForm, self).__init__(*args, **kwargs)
        posizioni = Posizione.objects.filter(studente=studente)
        self.fields["partenza"].query_set = posizioni
        self.fields["arrivo"].query_set = posizioni
