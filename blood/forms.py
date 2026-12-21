from django import forms
from . import models

class BloodForm(forms.ModelForm):
    class Meta:
        model = models.Stock
        fields = ['bloodgroup', 'unit']
        bloodgroup = forms.ChoiceField(
        choices=[
            ('', 'Select Blood Group'),
            ('A+', 'A+'), ('A-', 'A-'),
            ('B+', 'B+'), ('B-', 'B-'),
            ('AB+', 'AB+'), ('AB-', 'AB-'),
            ('O+', 'O+'), ('O-', 'O-'),
        ],
        widget=forms.Select(attrs={'class': 'input--style-5'})
    )
    unit = forms.IntegerField(min_value=0, widget=forms.NumberInput(attrs={'class': 'input--style-5'}))

class RequestForm(forms.ModelForm):
    class Meta:
        model = models.BloodRequest
        fields = ['patient_name', 'patient_age', 'reason', 'bloodgroup', 'unit']
    bloodgroup = forms.ChoiceField(
        choices=[
            ('', 'Select Blood Group'),
            ('O+', 'O+'), ('O-', 'O-'),
            ('A+', 'A+'), ('A-', 'A-'),
            ('B+', 'B+'), ('B-', 'B-'),
            ('AB+', 'AB+'), ('AB-', 'AB-'),
        ],
        required=True,
        widget=forms.Select(attrs={'class': 'input--style-5'})
    )
    patient_name = forms.CharField(required=True, widget=forms.TextInput(attrs={'class': 'input--style-5'}))
    patient_age = forms.IntegerField(required=True, min_value=0, widget=forms.NumberInput(attrs={'class': 'input--style-5'}))
    reason = forms.CharField(
        required=True,
        widget=forms.Textarea(attrs={'class': 'input--style-5', 'rows': 3, 'style': 'height: 60px; width: 100%;'})
    )
    unit = forms.IntegerField(required=True, min_value=1, widget=forms.NumberInput(attrs={'class': 'input--style-5'}))
