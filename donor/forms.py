from django import forms
from django.contrib.auth.models import User
from . import models
from bloodbankmanagement.constants import BLOOD_GROUP_CHOICES
from django.core.validators import RegexValidator

class DonorUserForm(forms.ModelForm):
    password = forms.CharField(
        required=False,
        widget=forms.PasswordInput(render_value=True)
    )
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'username', 'password']

class DonorForm(forms.ModelForm):
    bloodgroup = forms.ChoiceField(
        choices=BLOOD_GROUP_CHOICES,
        required=True
    )
    gender = forms.ChoiceField(
        choices=[('Male', 'Male'), ('Female', 'Female'), ('Other', 'Other')],
        required=True,
        widget=forms.RadioSelect
    )
    mobile = forms.CharField(
        max_length=10,
        validators=[RegexValidator(regex=r'^\d{10}$', message="Mobile number must be 10 digits.")],
        required=True
    )
    class Meta:
        model = models.Donor
        fields = ['bloodgroup', 'address', 'mobile', 'profile_pic', 'age', 'weight','gender']
        widgets = {
            'age': forms.NumberInput(attrs={'min': 18}),
            'weight': forms.NumberInput(attrs={'min': 50}),
        }

    def clean_age(self):
        age = self.cleaned_data.get('age')
        if age < 18:
            raise forms.ValidationError("Age must be at least 18.")
        return age

    def clean_weight(self):
        weight = self.cleaned_data.get('weight')
        if weight < 50:
            raise forms.ValidationError("Weight must be at least 50 kg.")
        return weight

class DonationForm(forms.ModelForm):
    class Meta:
        model = models.BloodDonate
        fields = ['disease', 'unit']

class DonorUpdateForm(forms.ModelForm):
    class Meta:
        model = models.Donor
        fields = ['profile_pic', 'mobile', 'address', 'age','weight']  # Added weight here
        widgets = {
            'address': forms.Textarea(attrs={'rows': 3}),
            
        }
