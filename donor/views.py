from django.shortcuts import render, redirect, reverse
from . import forms, models
from django.db.models import Sum, Q
from django.contrib.auth.models import Group
from django.http import HttpResponseRedirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.conf import settings
from datetime import date, timedelta, datetime
from django.core.mail import send_mail
from django.contrib.auth.models import User
from blood import forms as bforms
from blood import models as bmodels
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .forms import DonorUpdateForm
from .models import Donor

def donor_signup_view(request):
    print(f"Request method: {request.method}, URL: {request.path}")
    userForm = forms.DonorUserForm()
    donorForm = forms.DonorForm()
    mydict = {'userForm': userForm, 'donorForm': donorForm}
    if request.method == 'POST':
        userForm = forms.DonorUserForm(request.POST)
        donorForm = forms.DonorForm(request.POST, request.FILES)
        if userForm.is_valid() and donorForm.is_valid():
            user = userForm.save(commit=False)
            user.set_password(userForm.cleaned_data['password'])
            user.save()
            donor = donorForm.save(commit=False)
            donor.user = user
            donor.bloodgroup = donorForm.cleaned_data['bloodgroup']
            donor.save()
            my_donor_group = Group.objects.get_or_create(name='DONOR')
            my_donor_group[0].user_set.add(user)
            messages.success(request, "Signup successful! Please log in.")
            print("Redirecting to donor:donorlogin")
            return redirect('donor:donorlogin')  # Fixed redirect
        else:
            print("Form errors:", userForm.errors, donorForm.errors)
            messages.error(request, "Please correct the errors below.")
    return render(request, 'donor/donorsignup.html', context=mydict)

# Rest of the views remain unchanged
@login_required
def donor_dashboard_view(request):
    donor = models.Donor.objects.get(user_id=request.user.id)
    dict = {
        'requestpending': bmodels.BloodRequest.objects.filter(request_by_donor=donor, status='Pending').count(),
        'requestapproved': bmodels.BloodRequest.objects.filter(request_by_donor=donor, status='Approved').count(),
        'requestmade': bmodels.BloodRequest.objects.filter(request_by_donor=donor).count(),
        'requestrejected': bmodels.BloodRequest.objects.filter(request_by_donor=donor, status='Rejected').count(),
    }
    return render(request, 'donor/donor_dashboard.html', context=dict)

@login_required
def donate_blood_view(request):
    donor = models.Donor.objects.get(user_id=request.user.id)
    donation_form = forms.DonationForm()
    # Check for the time since last donation
    latest_donation = models.BloodDonate.objects.filter(donor=donor).order_by('-date').first()
    remaining_days = 0
    can_donate = True
    next_donation_date = None

    if latest_donation:
        days_since_last_donation = (datetime.now().date() - latest_donation.date).days
        if days_since_last_donation < 90:
            can_donate = False
            remaining_days = 90 - days_since_last_donation
            next_donation_date = latest_donation.date + timedelta(days=90)

    if request.method == 'POST':
        if not can_donate:
            error_message = f'You can donate blood again after {remaining_days} days on {next_donation_date.strftime("%Y-%m-%d")}.'
            return render(request, 'donor/donate_blood.html', {
                'donation_form': donation_form,
                'donor': donor,
                'error': error_message,
            })

        donation_form = forms.DonationForm(request.POST)
        if donation_form.is_valid():
            blood_donate = donation_form.save(commit=False)
            blood_donate.donor = donor
            blood_donate.bloodgroup = donor.bloodgroup
            blood_donate.save()
            messages.success(request, "Donation request submitted successfully.")
            return HttpResponseRedirect('donation-history')

    return render(request, 'donor/donate_blood.html', {
        'donation_form': donation_form,
        'donor': donor,
    })

@login_required
def donation_history_view(request):
    donor = models.Donor.objects.get(user_id=request.user.id)
    donations = models.BloodDonate.objects.filter(donor=donor)
    return render(request, 'donor/donation_history.html', {'donations': donations})

@login_required
def make_request_view(request):
    donor = models.Donor.objects.get(user_id=request.user.id)
    initial_data = {
        'bloodgroup': donor.bloodgroup,
        'patient_name': f"{donor.user.first_name} {donor.user.last_name}",
    }
    request_form = bforms.RequestForm(initial=initial_data)
    if request.method == 'POST':
        request_form = bforms.RequestForm(request.POST, initial=initial_data)
        if request_form.is_valid():
            blood_request = request_form.save(commit=False)
            blood_request.request_by_donor = donor
            blood_request.bloodgroup = request_form.cleaned_data['bloodgroup']
            blood_request.save()
            messages.success(request, "Blood request submitted successfully.")
            return HttpResponseRedirect('request-history')
        else:
            messages.error(request, "Please correct the errors below.")
    return render(request, 'donor/makerequest.html', {'request_form': request_form})

@login_required
def request_history_view(request):
    donor = models.Donor.objects.get(user_id=request.user.id)
    blood_request = bmodels.BloodRequest.objects.filter(request_by_donor=donor)
    return render(request, 'donor/request_history.html', {'blood_request': blood_request})

@login_required
def update_profile_view(request):
    donor = get_object_or_404(Donor, user_id=request.user.id)

    if request.method == 'POST':
        form = DonorUpdateForm(request.POST, request.FILES, instance=donor)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile uploaded successfully.")
            return redirect('donor:update_profile')
    else:
        form = DonorUpdateForm(instance=donor)

    # Pass form to the template
    return render(request, 'donor/update_profile.html', {'form': form})
