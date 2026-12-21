from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator, RegexValidator
from bloodbankmanagement.constants import BLOOD_GROUP_CHOICES

class Donor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    profile_pic = models.ImageField(upload_to='profile_pic/Donor/', null=True, blank=True)
    gender = models.CharField(max_length=10, choices=[('Male', 'Male'), ('Female', 'Female'), ('Other', 'Other')])
    bloodgroup = models.CharField(max_length=3, choices=BLOOD_GROUP_CHOICES, blank=False)
    address = models.CharField(max_length=70)
    mobile = models.CharField(
        max_length=10,
        validators=[RegexValidator(regex=r'^\d{10}$', message="Mobile number must be 10 digits.")],
        null=False,
        blank=False
    )
    age = models.PositiveIntegerField(validators=[MinValueValidator(18)])
    weight = models.PositiveIntegerField(validators=[MinValueValidator(50)])
    
    @property
    def get_name(self):
        return f"{self.user.first_name} {self.user.last_name}"
    
    @property
    def get_instance(self):
        return self
    
    def __str__(self):
        return self.get_name

class BloodDonate(models.Model):
    donor = models.ForeignKey(Donor, on_delete=models.CASCADE)
    disease = models.CharField(max_length=100, default="Nothing")
    unit = models.PositiveIntegerField(
        default=0,
        validators=[MinValueValidator(350), MaxValueValidator(450)]
    )
    status = models.CharField(max_length=20, default="Pending")
    date = models.DateField(auto_now_add=True)
    
    def __str__(self):
        return f"Donation by {self.donor.get_name} on {self.date} - {self.unit} ml"