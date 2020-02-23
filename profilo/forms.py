from django import forms


class VerificaEmailForm(forms.Form):
    codice = forms.CharField(widget=forms.TextInput(attrs={"class": "uk-input uk-input uk-form-width-medium"}))
