from django import forms

from .models import Tragitto, Posizione, Giorno

from django.contrib.admin.widgets import AdminDateWidget

import datetime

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
        self.fields["partenza"].queryset = posizioni
        self.fields["arrivo"].queryset = posizioni
        self.fields["giorni"].required = False
        self.fields["data"].required = False

    def clean(self):
        cleaned_data = super().clean()
        if cleaned_data.get("partenza") == cleaned_data.get("arrivo"):
            raise forms.ValidationError("Partenza e arrivo non possono essere la stessa posizione")
        if not (bool(cleaned_data.get("giorni")) or bool(cleaned_data.get("data"))):
            raise forms.ValidationError("Per favore immetti o i giorni della settimana o la data")
        if cleaned_data.get("orario_partenza") > cleaned_data.get("orario_arrivo"):
            raise forms.ValidationError("La partenza non può essere prima dell'arrivo")
        return cleaned_data

posizioni = Posizione.objects.all()

class CercaPassaggioForm(forms.Form):
    data = forms.DateField(initial=datetime.date.today, required=False, widget=forms.DateInput(attrs={"placeholder": "scegli la data", "class": "uk-input datepicker", "format": "%d/%m/%Y"}))
    ora = forms.TimeField(required=False, widget=forms.TimeInput(attrs={"placeholder": "HH:MM", "class": "uk-input"}))
    delta_minuti = forms.IntegerField(initial=30, widget=forms.NumberInput(attrs={"class": "uk-input", "placeholder": "inserisci la differenza in minuti"}))
    partenza = forms.ModelChoiceField(required=False, to_field_name="nome", queryset=posizioni, widget=forms.Select(attrs={"class": "uk-select"}))
    arrivo = forms.ModelChoiceField(required=False, to_field_name="nome", queryset=posizioni, widget=forms.Select(attrs={"class": "uk-select"}))
    delta_kilometri = forms.IntegerField(initial=5, required=False, widget=forms.NumberInput(attrs={"class": "uk-input", "placeholder": "inserisci la differenza in km"}))

    def __init__(self, studente, *args, **kwargs):
        super(CercaPassaggioForm, self).__init__(*args, **kwargs)
        posizioni = Posizione.objects.filter(studente=studente)
        self.fields["partenza"].queryset = posizioni
        self.fields["arrivo"].queryset = posizioni

    def clean(self):
        cleaned_data = super().clean()
        print(cleaned_data)
        if cleaned_data.get("ora") and cleaned_data.get("delta_minuti"):
            if cleaned_data.get("delta_minuti") < 0 or cleaned_data.get("delta_kilometri"):
                raise forms.ValidationError("Il delta non può essere negativo")
            return cleaned_data
        if cleaned_data.get("ora") and cleaned_data.get("delta_minuti")==None:
            raise forms.ValidationError("Per favore immetti anche la differenza in minuti")
        return cleaned_data
