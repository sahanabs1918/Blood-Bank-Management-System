from django.shortcuts import render, redirect, reverse
from . import forms, models
from django.db.models import Sum, Q
from django.contrib.auth.models import Group
from django.http import HttpResponseRedirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.conf import settings
from datetime import date, timedelta
from django.core.mail import send_mail
from django.contrib.auth.models import User
from donor import models as dmodels
from patient import models as pmodels
from donor import forms as dforms
from patient import forms as pforms
from django.contrib import messages
from bloodbankmanagement.constants import BLOOD_GROUP_CHOICES
from django.shortcuts import render, redirect, get_object_or_404

def home_view(request):
    x = models.Stock.objects.all()
    if len(x) == 0:
        blood1 = models.Stock(bloodgroup="A+", unit=0)
        blood1.save()
        blood2 = models.Stock(bloodgroup="A-", unit=0)
        blood2.save()
        blood3 = models.Stock(bloodgroup="B+", unit=0)
        blood3.save()
        blood4 = models.Stock(bloodgroup="B-", unit=0)
        blood4.save()
        blood5 = models.Stock(bloodgroup="AB+", unit=0)
        blood5.save()
        blood6 = models.Stock(bloodgroup="AB-", unit=0)
        blood6.save()
        blood7 = models.Stock(bloodgroup="O+", unit=0)
        blood7.save()
        blood8 = models.Stock(bloodgroup="O-", unit=0)
        blood8.save()

    if request.user.is_authenticated:
        return HttpResponseRedirect('afterlogin')
    return render(request, 'blood/index.html')

def is_donor(user):
    return user.groups.filter(name='DONOR').exists()

def is_patient(user):
    return user.groups.filter(name='PATIENT').exists()

def afterlogin_view(request):
    if is_donor(request.user):
        return redirect('donor:donor-dashboard')
    elif is_patient(request.user):
        return redirect('patient:patient-dashboard')
    else:
        return redirect('admin-dashboard')
    
@login_required(login_url='adminlogin')
def admin_dashboard_view(request):
    totalunit = models.Stock.objects.aggregate(Sum('unit'))
    patients = pmodels.Patient.objects.all()
    blood_requests = models.BloodRequest.objects.all()

    context = {
        'A1': models.Stock.objects.get(bloodgroup="A+"),
        'A2': models.Stock.objects.get(bloodgroup="A-"),
        'B1': models.Stock.objects.get(bloodgroup="B+"),
        'B2': models.Stock.objects.get(bloodgroup="B-"),
        'AB1': models.Stock.objects.get(bloodgroup="AB+"),
        'AB2': models.Stock.objects.get(bloodgroup="AB-"),
        'O1': models.Stock.objects.get(bloodgroup="O+"),
        'O2': models.Stock.objects.get(bloodgroup="O-"),
        'totaldonors': dmodels.Donor.objects.count(),
        'totalbloodunit': totalunit['unit__sum'] or 0,
        'totalrequest': models.BloodRequest.objects.count(),
        'totalapprovedrequest': models.BloodRequest.objects.filter(status='Approved').count(),
        'patients': patients,
        'blood_requests': blood_requests,
    }
    return render(request, 'blood/admin_dashboard.html', context=context)


@login_required(login_url='adminlogin')
def admin_blood_view(request):
    blood_groups = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
    blood_stock = {}

    for bg in blood_groups:
        blood_stock[bg] = get_object_or_404(models.Stock, bloodgroup=bg)

    context = {
        'bloodForm': forms.BloodForm(),
        'A1': blood_stock["A+"],
        'A2': blood_stock["A-"],
        'B1': blood_stock["B+"],
        'B2': blood_stock["B-"],
        'AB1': blood_stock["AB+"],
        'AB2': blood_stock["AB-"],
        'O1': blood_stock["O+"],
        'O2': blood_stock["O-"],
    }

    if request.method == 'POST':
        bloodForm = forms.BloodForm(request.POST)
        if bloodForm.is_valid():
            bloodgroup = bloodForm.cleaned_data['bloodgroup']
            added_units = bloodForm.cleaned_data['unit']
            stock = get_object_or_404(models.Stock, bloodgroup=bloodgroup)
            stock.unit += added_units  # Add new units to existing units
            stock.save()
            return redirect('admin-blood')

    return render(request, 'blood/admin_blood.html', context=context)

@login_required(login_url='adminlogin')
def admin_donor_view(request):
    donors = dmodels.Donor.objects.all()
    return render(request, 'blood/admin_donor.html', {'donors': donors})

@login_required(login_url='adminlogin')
def update_donor_view(request, pk):
    donor = get_object_or_404(dmodels.Donor, id=pk)
    user = donor.user
    userForm = dforms.DonorUserForm(instance=user)
    donorForm = dforms.DonorForm(instance=donor)
    
    if request.method == 'POST':
        userForm = dforms.DonorUserForm(request.POST, instance=user)
        donorForm = dforms.DonorForm(request.POST, request.FILES, instance=donor)
        if userForm.is_valid() and donorForm.is_valid():
            user = userForm.save(commit=False)
            password = userForm.cleaned_data.get('password')
            if password:
                user.set_password(password)
            user.save()
            donorForm.save()
            messages.success(request, "Donor details updated successfully.")
            return redirect('admin-donor')
    
    context = {
        'userForm': userForm,
        'donorForm': donorForm,
        'donor': donor,
    }
    return render(request, 'blood/update_donor.html', context)

@login_required(login_url='adminlogin')
def delete_donor_view(request, pk):
    donor = dmodels.Donor.objects.get(id=pk)
    user = User.objects.get(id=donor.user_id)
    user.delete()
    donor.delete()
    return HttpResponseRedirect('/admin-donor')

@login_required(login_url='adminlogin')
def admin_patient_view(request):
    patients = pmodels.Patient.objects.all()
    blood_requests = models.BloodRequest.objects.select_related('request_by_patient', 'request_by_donor').all()
    context = {
        'patients': patients,
        'blood_requests': blood_requests,
    }
    return render(request, 'blood/admin_patient.html', context)


@login_required(login_url='adminlogin')
def update_patient_view(request, pk):
    patient = pmodels.Patient.objects.get(id=pk)
    user = patient.user  # Safer and cleaner than manually querying

    if request.method == 'POST':
        userForm = pforms.PatientUserForm(request.POST, instance=user)
        patientForm = pforms.PatientForm(request.POST, request.FILES, instance=patient)

        if userForm.is_valid() and patientForm.is_valid():
            user = userForm.save(commit=False)
            password = userForm.cleaned_data.get('password')
            
            # Update password only if it was changed in the form
            if password and not user.check_password(password):
                user.set_password(password)

            user.save()

            patient = patientForm.save(commit=False)
            patient.user = user
            patient.bloodgroup = patientForm.cleaned_data['bloodgroup']
            patient.save()

            return redirect('admin-patient')
    else:
        userForm = pforms.PatientUserForm(instance=user)
        patientForm = pforms.PatientForm(instance=patient)

    context = {'userForm': userForm, 'patientForm': patientForm}
    return render(request, 'blood/update_patient.html', context=context)

@login_required(login_url='adminlogin')
def delete_patient_view(request, pk):
    patient = pmodels.Patient.objects.get(id=pk)
    user = User.objects.get(id=patient.user_id)
    user.delete()
    patient.delete()
    return HttpResponseRedirect('/admin-patient')

@login_required(login_url='adminlogin')
def admin_request_view(request):
    requests = models.BloodRequest.objects.all().filter(status='Pending')
    return render(request, 'blood/admin_request.html', {'requests': requests})

@login_required(login_url='adminlogin')
def admin_request_history_view(request):
    requests = models.BloodRequest.objects.all().exclude(status='Pending')
    return render(request, 'blood/admin_request_history.html', {'requests': requests})

@login_required(login_url='adminlogin')
def admin_donation_view(request):
    donations = dmodels.BloodDonate.objects.all()
    return render(request, 'blood/admin_donation.html', {'donations': donations})

@login_required(login_url='adminlogin')
def update_approve_status_view(request, pk):
    blood_request = models.BloodRequest.objects.get(id=pk)
    blood_request.status = 'Approved'
    blood_request.save()
    return HttpResponseRedirect('/admin-request')

@login_required(login_url='adminlogin')
def update_reject_status_view(request, pk):
    req = models.BloodRequest.objects.get(id=pk)
    req.status = "Rejected"
    req.save()
    return HttpResponseRedirect('/admin-request')

@login_required(login_url='adminlogin')
def approve_donation_view(request, pk):
    donation = dmodels.BloodDonate.objects.get(id=pk)
    donation_blood_group = donation.donor.bloodgroup
    donation_blood_unit = donation.unit
    stock = models.Stock.objects.get(bloodgroup=donation_blood_group)
    stock.unit = stock.unit + donation_blood_unit
    stock.save()
    donation.status = 'Approved'
    donation.save()
    return HttpResponseRedirect('/admin-donation')

@login_required(login_url='adminlogin')
def reject_donation_view(request, pk):
    donation = dmodels.BloodDonate.objects.get(id=pk)
    donation.status = 'Rejected'
    donation.save()
    return HttpResponseRedirect('/admin-donation')

@login_required(login_url='adminlogin')
def patient_donor_view(request):
    blood_requests = models.BloodRequest.objects.all()
    return render(request, 'blood/patient_donor.html', {'blood_requests': blood_requests})


@login_required(login_url='adminlogin')
def donor_search_view(request):
    blood_group = request.GET.get('blood_group')
    count = None
    donors = None

    if blood_group:
        donors = dmodels.Donor.objects.filter(bloodgroup__iexact=blood_group)
        count = donors.count()

    context = {
        'blood_group': blood_group,
        'count': count,
        'donors': donors,
        'blood_groups': BLOOD_GROUP_CHOICES,  # <-- pass this to template!
    }
    return render(request, 'blood/admin_donor.html', context)

def admin_donor_view(request):
    blood_groups = [('A+', 'A+'), ('A-', 'A-'), ('B+', 'B+'), ('B-', 'B-'),
                    ('AB+', 'AB+'), ('AB-', 'AB-'), ('O+', 'O+'), ('O-', 'O-')]
    donors = dmodels.Donor.objects.all()
    return render(request, 'blood/admin_donor.html', {'donors': donors, 'blood_groups': blood_groups})


@login_required(login_url='adminlogin')
def patient_search_view(request):
    blood_group = request.GET.get('blood_group')
    count = None
    patients = None

    if blood_group:
        patients = pmodels.Patient.objects.filter(bloodgroup__iexact=blood_group)
        count = patients.count()

    context = {
        'blood_group': blood_group,
        'count': count,
        'patients': patients,
        'blood_groups': BLOOD_GROUP_CHOICES,
    }
    return render(request, 'blood/admin_patient.html', context)

def admin_patient_view(request):
    blood_groups = [('A+', 'A+'), ('A-', 'A-'), ('B+', 'B+'), ('B-', 'B-'),
                    ('AB+', 'AB+'), ('AB-', 'AB-'), ('O+', 'O+'), ('O-', 'O-')]
    patients = pmodels.Patient.objects.all()
    return render(request, 'blood/admin_patient.html', {'patients': patients, 'blood_groups': blood_groups})
