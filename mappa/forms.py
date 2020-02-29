from django import forms

from .models import Tragitto, Posizione, Giorno

from django.contrib.admin.widgets import AdminDateWidget

years = ["2020", "2021"]

class CreaTragittoForm(forms.ModelForm):
    class Meta:
        model = Tragitto
        fields = ["partenza", "arrivo", "capienza", "orario_partenza", "orario_arrivo", "giorni", "si_ripete", "data"]
        widgets = {
                   "giorni": forms.CheckboxSelectMultiple(),
                   "partenza": forms.Select(attrs={"class": "uk-select"}),
                   "arrivo": forms.Select(attrs={"class": "uk-select"}),
                   "capienza": forms.NumberInput(attrs={"class": "uk-input", "placeholder": "numero posti"}),
                   "orario_partenza": forms.TimeInput(format="%H:%M", attrs={"class": "uk-input", "placeholder": "HH:MM"}),
                   "orario_arrivo": forms.TimeInput(format="%H:%M", attrs={"class": "uk-input", "placeholder": "HH:MM"}),
                   "si_ripete": forms.CheckboxInput(attrs={"class": "uk-checkbox"}),
                   "data": forms.TimeInput(attrs={"placeholder": "scegli la data", "class": "uk-input datepicker", "format": "%d/%m/%Y"}),
        }

    def __init__(self, studente, *args, **kwargs):
        super(CreaTragittoForm, self).__init__(*args, **kwargs)
        posizioni = Posizione.objects.filter(studente=studente)
        self.fields["partenza"].query_set = posizioni
        self.fields["arrivo"].query_set = posizioni
        self.fields["giorni"].required = False
        self.fields["data"].required = False

    def clean(self):
        cleaned_data = super().clean()
        if cleaned_data.get("partenza") == cleaned_data.get("arrivo"):
            raise forms.ValidationError("Partenza e arrivo non possono essere la stessa posizione")
        if not (bool(cleaned_data.get("giorni")) or bool(cleaned_data.get("data"))):
            raise forms.ValidationError("Per favore immetti o i giorni della settimana o la data")
        return cleaned_data
