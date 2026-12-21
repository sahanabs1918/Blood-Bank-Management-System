from django import forms
from django.contrib.auth.models import User
from django.core.validators import RegexValidator
from . import models
from blood import models as bmodels
from donor.models import BLOOD_GROUP_CHOICES  # Import from donor.models

class BloodRequestForm(forms.Form):
    bloodgroup = forms.ChoiceField(choices=BLOOD_GROUP_CHOICES, required=True)

class LoginForm(forms.Form):
    username = forms.CharField(
        required=True,
        widget=forms.TextInput(attrs={'class': 'input--style-5'})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'input--style-5'}),
        required=True
    )

class PatientUserForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'username', 'password']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'input--style-5', 'required': 'true'}),
            'last_name': forms.TextInput(attrs={'class': 'input--style-5', 'required': 'true'}),
            'username': forms.TextInput(attrs={'class': 'input--style-5', 'required': 'true'}),
            'password': forms.PasswordInput(attrs={'class': 'input--style-5', 'required': 'true'}),
        }

class PatientForm(forms.ModelForm):
    mobile = forms.CharField(
        required=True,
        max_length=10,
        min_length=10,
        validators=[
            RegexValidator(
                regex=r'^[0-9]{10}$',
                message='Enter a valid 10-digit mobile number (numbers only).',
                code='invalid_mobile'
            )
        ],
        widget=forms.TextInput(attrs={
            'class': 'input--style-5',
            'required': 'true',
            'pattern': r'\d{10}',
            'title': 'Enter exactly 10 digits'
        })
    )
    address = forms.CharField(
        required=True,
        widget=forms.TextInput(attrs={'class': 'input--style-5', 'required': 'true'})
    )
    bloodgroup = forms.ChoiceField(
        choices=BLOOD_GROUP_CHOICES,
        required=True,
        widget=forms.Select(attrs={'class': 'input--style-5 rs-select2 js-select-simple select--no-search'})
    )

    class Meta:
        model = models.Patient
        fields = ['age', 'bloodgroup', 'disease', 'address', 'doctorname', 'mobile', 'profile_pic']
        widgets = {
            'age': forms.NumberInput(attrs={'class': 'input--style-5', 'required': 'true'}),
            'disease': forms.TextInput(attrs={'class': 'input--style-5', 'required': 'true'}),
            'doctorname': forms.TextInput(attrs={'class': 'input--style-5', 'required': 'true'}),
            'profile_pic': forms.FileInput(attrs={'class': 'input--style-5', 'required': 'true'}),
        }

class BloodGroupSearchForm(forms.Form):
    bloodgroup = forms.ChoiceField(
        choices=BLOOD_GROUP_CHOICES,
        required=True,
        widget=forms.Select(attrs={'class': 'input--style-5 rs-select2 js-select-simple select--no-search'})
    )

class RequestForm(forms.ModelForm):
    bloodgroup = forms.ChoiceField(
        choices=BLOOD_GROUP_CHOICES,
        required=True,
        widget=forms.Select(attrs={'class': 'input--style-5 rs-select2 js-select-simple select--no-search'})
    )
    patient_name = forms.CharField(
        required=True,
        widget=forms.TextInput(attrs={'class': 'input--style-5'})
    )
    patient_age = forms.IntegerField(
        required=True,
        min_value=0,
        widget=forms.NumberInput(attrs={'class': 'input--style-5'})
    )
    reason = forms.CharField(
        required=True,
        widget=forms.Textarea(attrs={
            'class': 'input--style-5',
            'rows': 3,
            'style': 'height: 60px; width: 100%;'
        })
    )
    unit = forms.IntegerField(
        required=True,
        min_value=1,
        initial=350,
        widget=forms.NumberInput(attrs={'class': 'input--style-5'})
    )

    class Meta:
        model = bmodels.BloodRequest
        fields = ['patient_name', 'patient_age', 'reason', 'bloodgroup', 'unit']