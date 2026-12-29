import datetime

from django import forms

from .models import Tragitto, Posizione


class CreaTragittoForm(forms.ModelForm):
    data = forms.DateField(
        required=False,
        input_formats=["%d/%m/%Y", "%Y-%m-%d"],
        widget=forms.DateInput(
            format="%d/%m/%Y",
            attrs={"placeholder": "scegli la data", "class": "uk-input datepicker"},
        ),
    )

    class Meta:
        model = Tragitto
        fields = ["partenza", "arrivo", "capienza", "orario_partenza", "orario_arrivo", "giorni", "si_ripete", "data"]
        widgets = {
            "giorni": forms.CheckboxSelectMultiple(),
            "partenza": forms.Select(attrs={"class": "uk-select"}),
            "arrivo": forms.Select(attrs={"class": "uk-select"}),
            "capienza": forms.NumberInput(attrs={"class": "uk-input", "placeholder": "numero posti", "min": "1"}),
            "orario_partenza": forms.TimeInput(format="%H:%M", attrs={"class": "uk-input", "placeholder": "HH:MM"}),
            "orario_arrivo": forms.TimeInput(format="%H:%M", attrs={"class": "uk-input", "placeholder": "HH:MM"}),
            "si_ripete": forms.CheckboxInput(attrs={"class": "uk-checkbox"}),
        }

    def __init__(self, studente, *args, **kwargs):
        super().__init__(*args, **kwargs)
        posizioni = Posizione.objects.filter(studente=studente)
        self.fields["partenza"].queryset = posizioni
        self.fields["arrivo"].queryset = posizioni
        self.fields["giorni"].required = False

    def clean(self):
        cleaned_data = super().clean()
        if cleaned_data.get("partenza") and cleaned_data.get("partenza") == cleaned_data.get("arrivo"):
            raise forms.ValidationError("Partenza e arrivo non possono essere la stessa posizione")
        if not (cleaned_data.get("giorni") or cleaned_data.get("data")):
            raise forms.ValidationError("Per favore immetti o i giorni della settimana o la data")
        partenza = cleaned_data.get("orario_partenza")
        arrivo = cleaned_data.get("orario_arrivo")
        if partenza and arrivo and partenza > arrivo:
            raise forms.ValidationError("La partenza non può essere dopo l'arrivo")
        return cleaned_data


class CercaPassaggioForm(forms.Form):
    data = forms.DateField(
        initial=datetime.date.today,
        required=False,
        input_formats=["%d/%m/%Y", "%Y-%m-%d"],
        widget=forms.DateInput(
            format="%d/%m/%Y",
            attrs={"placeholder": "scegli la data", "class": "uk-input datepicker"},
        ),
    )
    ora = forms.TimeField(
        required=False,
        widget=forms.TimeInput(attrs={"placeholder": "HH:MM", "class": "uk-input"}),
    )
    delta_minuti = forms.IntegerField(
        initial=30,
        min_value=0,
        required=False,
        widget=forms.NumberInput(attrs={"class": "uk-input", "placeholder": "inserisci la differenza in minuti"}),
    )
    partenza = forms.ModelChoiceField(
        required=False,
        queryset=Posizione.objects.none(),
        widget=forms.Select(attrs={"class": "uk-select"}),
    )
    arrivo = forms.ModelChoiceField(
        required=False,
        queryset=Posizione.objects.none(),
        widget=forms.Select(attrs={"class": "uk-select"}),
    )
    delta_kilometri = forms.IntegerField(
        initial=5,
        min_value=0,
        required=False,
        widget=forms.NumberInput(attrs={"class": "uk-input", "placeholder": "inserisci la differenza in km"}),
    )

    def __init__(self, studente, *args, **kwargs):
        super().__init__(*args, **kwargs)
        posizioni = Posizione.objects.filter(studente=studente)
        self.fields["partenza"].queryset = posizioni
        self.fields["arrivo"].queryset = posizioni

    def clean(self):
        cleaned_data = super().clean()
        if cleaned_data.get("ora") and cleaned_data.get("delta_minuti") is None:
            raise forms.ValidationError("Per favore immetti anche la differenza in minuti")
        return cleaned_data
