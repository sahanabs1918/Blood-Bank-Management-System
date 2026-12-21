from django.db import models
from django.contrib.auth.models import User
from bloodbankmanagement.constants import BLOOD_GROUP_CHOICES

BLOOD_GROUP_CHOICES = [
    ('A+', 'A+'), ('A-', 'A-'),
    ('B+', 'B+'), ('B-', 'B-'),
    ('AB+', 'AB+'), ('AB-', 'AB-'),
    ('O+', 'O+'), ('O-', 'O-'),
]

class Patient(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    profile_pic = models.ImageField(upload_to='profile_pic/Patient/', null=True, blank=True)
    age = models.PositiveIntegerField()
    bloodgroup = models.CharField(max_length=3, choices=BLOOD_GROUP_CHOICES)
    disease = models.CharField(max_length=100)
    doctorname = models.CharField(max_length=50)
    address = models.CharField(max_length=40)
    mobile = models.CharField(max_length=20, null=False)

    @property
    def get_name(self):
        return f"{self.user.first_name} {self.user.last_name}"

    @property
    def get_instance(self):
        return self

    def __str__(self):
        return f"{self.user.first_name} {self.user.last_name} ({self.bloodgroup})"