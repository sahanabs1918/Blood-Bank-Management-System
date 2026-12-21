from django.db import models
from patient import models as pmodels
from donor import models as dmodels

class Stock(models.Model):
    bloodgroup=models.CharField(max_length=10)
    unit=models.PositiveIntegerField(default=0)
    
    def __str__(self):
        return self.bloodgroup

class BloodRequest(models.Model):
    BLOOD_GROUP_CHOICES = [
        ('A+', 'A+'),
        ('A-', 'A-'),
        ('B+', 'B+'),
        ('B-', 'B-'),
        ('AB+', 'AB+'),
        ('AB-', 'AB-'),
        ('O+', 'O+'),
        ('O-', 'O-'),
    ]

    request_by_patient = models.ForeignKey(pmodels.Patient, null=True, on_delete=models.CASCADE)
    request_by_donor = models.ForeignKey(dmodels.Donor, null=True, blank=True, on_delete=models.CASCADE)
    patient_name = models.CharField(max_length=30)
    patient_age = models.PositiveIntegerField()
    reason = models.CharField(max_length=500)
    bloodgroup = models.CharField(max_length=10, choices=BLOOD_GROUP_CHOICES)  # <- attach here
    unit = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=20, default="Pending")
    date = models.DateField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.request_by_donor:
            matching_donors = dmodels.Donor.objects.filter(bloodgroup=self.bloodgroup)
            if matching_donors.exists():
                self.request_by_donor = matching_donors.first()
            else:
                default_donor = dmodels.Donor.objects.first()
                if default_donor:
                    self.request_by_donor = default_donor
        super().save(*args, **kwargs)

    def __str__(self):
        return f"BloodRequest for {self.patient_name} ({self.bloodgroup})"   