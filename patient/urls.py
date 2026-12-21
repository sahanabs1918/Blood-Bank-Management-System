from django.urls import path
from . import views

urlpatterns = [
    path('patientsignup/', views.patient_signup_view, name='patientsignup'),
    path('patientlogin/', views.patientlogin_view, name='patientlogin'),
    path('patient-dashboard/', views.patient_dashboard_view, name='patient-dashboard'),
    path('make-request/', views.make_request_view, name='make-request'),
    path('my-request/', views.my_request_view, name='my-request'),
    path('find-donors/', views.find_donors_view, name='find-donors'),
]
