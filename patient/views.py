from django.shortcuts import render, redirect
from django.contrib import messages
from datetime import datetime, timedelta
from . import forms, models
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group
from blood import forms as bforms
from blood import models as bmodels
from donor.models import Donor, BloodDonate
from bloodbankmanagement.constants import BLOOD_GROUP_CHOICES
import urllib.parse
from donor.models import Donor
from .models import Patient
from blood.models import BloodRequest  
from django.shortcuts import render, redirect, get_object_or_404


def patientlogin_view(request):
    form = forms.LoginForm()
    if request.method == 'POST':
        form = forms.LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('patient-dashboard')
            else:
                form.add_error(None, "Invalid username or password")
    return render(request, 'patient/patientlogin.html', {'form': form})

def patient_signup_view(request):
    userForm = forms.PatientUserForm()
    patientForm = forms.PatientForm()
    mydict = {'userForm': userForm, 'patientForm': patientForm}
    if request.method == 'POST':
        userForm = forms.PatientUserForm(request.POST)
        patientForm = forms.PatientForm(request.POST, request.FILES)
        if userForm.is_valid() and patientForm.is_valid():
            user = userForm.save(commit=False)
            user.set_password(userForm.cleaned_data['password'])
            user.save()
            patient = patientForm.save(commit=False)
            patient.user = user
            patient.save()
            my_patient_group = Group.objects.get_or_create(name='PATIENT')
            my_patient_group[0].user_set.add(user)
            messages.success(request, "Signup successful! Please log in.")
            return redirect('patientlogin')
        else:
            messages.error(request, "Please correct the errors below.")
    return render(request, 'patient/patientsignup.html', context=mydict)

@login_required
def patient_dashboard_view(request):
    patient = models.Patient.objects.get(user_id=request.user.id)
    context = {
        'requestpending': bmodels.BloodRequest.objects.filter(request_by_patient=patient, status='Pending').count(),
        'requestapproved': bmodels.BloodRequest.objects.filter(request_by_patient=patient, status='Approved').count(),
        'requestmade': bmodels.BloodRequest.objects.filter(request_by_patient=patient).count(),
        'requestrejected': bmodels.BloodRequest.objects.filter(request_by_patient=patient, status='Rejected').count(),
    }
    return render(request, 'patient/patient_dashboard.html', context=context)


@login_required
def make_request_view(request):
    patient = models.Patient.objects.get(user_id=request.user.id)
    bloodgroup = request.GET.get('bloodgroup', '').strip()
    valid_bloodgroups = [choice[0] for choice in BLOOD_GROUP_CHOICES]

    
    # Normalize bloodgroup
    bloodgroup = urllib.parse.unquote(bloodgroup)
    bloodgroup = bloodgroup.strip()

    # Handle truncated bloodgroup
    if bloodgroup and bloodgroup not in valid_bloodgroups:
        for suffix in ['+', '-']:
            full_bloodgroup = bloodgroup + suffix
            if full_bloodgroup in valid_bloodgroups:
                bloodgroup = full_bloodgroup
                print("Corrected bloodgroup to:", bloodgroup)
                break
        else:
            messages.error(request, f"Invalid blood group provided: '{bloodgroup}'. Please select a valid blood group.")
            bloodgroup = patient.bloodgroup

    # Validate against patient bloodgroup
    if bloodgroup != patient.bloodgroup:
        messages.error(request, f"Requested blood group '{bloodgroup}' must match your blood group '{patient.bloodgroup}'.")
        bloodgroup = patient.bloodgroup

    # Check donation history
    last_donation = BloodDonate.objects.filter(donor__user=patient.user).order_by('-date').first()
    if last_donation and (datetime.now().date() - last_donation.date).days < 30:
        messages.error(request, "You cannot make a Personal Blood Request within 30 days of your last donation.")
        return render(request, 'patient/makerequest.html', {
            'request_form': bforms.RequestForm(initial={
                'patient_name': f"{patient.user.first_name} {patient.user.last_name}",
                'patient_age': patient.age,
                'bloodgroup': bloodgroup,
            }),
            'bloodgroup': bloodgroup,
            'form_disabled': True,
        })

    # Prepopulate form with patient data
    initial_data = {
        'patient_name': f"{patient.user.first_name} {patient.user.last_name}",
        'patient_age': patient.age,
        'bloodgroup': bloodgroup,
    }

    if request.method == 'POST':
        request_form = bforms.RequestForm(request.POST, initial=initial_data)
        if request_form.is_valid():
            blood_request = request_form.save(commit=False)
            blood_request.request_by_patient = patient
            blood_request.bloodgroup = request_form.cleaned_data['bloodgroup']
            blood_request.save()
            messages.success(request, "Personal Blood Request submitted successfully.")
            return redirect('my-request')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        request_form = bforms.RequestForm(initial=initial_data)

    return render(request, 'patient/makerequest.html', {
        'request_form': request_form,
        'bloodgroup': bloodgroup,
        'form_disabled': False,
    })

@login_required
def find_donors_view(request):
    form = forms.BloodGroupSearchForm()
    donors = None
    valid_bloodgroups = [choice[0] for choice in forms.BLOOD_GROUP_CHOICES if choice[0]]

    if request.method == 'POST':
        form = forms.BloodGroupSearchForm(request.POST)
        if form.is_valid():
            bloodgroup = form.cleaned_data['bloodgroup']
            if bloodgroup not in valid_bloodgroups:
                messages.error(request, "Invalid blood group selected.")
            else:
                # Calculate the date 90 days ago
                three_months_ago = datetime.now().date() - timedelta(days=90)
                # Exclude donors who donated within the last 90 days
                donors = Donor.objects.filter(bloodgroup=bloodgroup).exclude(
                    blooddonate__date__gte=three_months_ago,
                    blooddonate__status='Approved'
                )
                if not donors.exists():
                    messages.info(request, "No eligible donors found for this blood group. They may have donated recently.")
        else:
            messages.error(request, "Please select a valid blood group.")
    return render(request, 'patient/find_donors.html', {'form': form, 'donors': donors})

@login_required
def my_request_view(request):
    patient = models.Patient.objects.get(user_id=request.user.id)
    blood_request = bmodels.BloodRequest.objects.filter(request_by_patient=patient)
    return render(request, 'patient/my_request.html', {'blood_request': blood_request})

# Example view: in patient/views.py or similar

def request_blood_from_donor(request, donor_id):
    if request.method == 'POST':
        donor = get_object_or_404(Donor, id=donor_id)
        patient = get_object_or_404(Patient, user=request.user)

        blood_request = BloodRequest.objects.create(
            request_by_patient=patient,
            request_by_donor=donor,
            patient_name=patient.get_name,  # or patient.name if you have .name field
            patient_age=patient.age,
            reason=request.POST['reason'],
            bloodgroup=patient.bloodgroup,
            unit=request.POST['unit'],
            status='Pending'
        )
        return redirect('some-success-page')
