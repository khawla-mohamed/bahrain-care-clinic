from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    # Patient management
    path("patients/", views.patient_list, name="patient_list"),
    path("patients/add/", views.patient_create, name="patient_create"),
    path("patients/<str:patient_id>/edit/", views.patient_update, name="patient_update"),
    path("patients/<str:patient_id>/delete/", views.patient_delete, name="patient_delete"),
    # Doctor management
    path("doctors/", views.doctor_list, name="doctor_list"),
    path("doctors/add/", views.doctor_create, name="doctor_create"),
    path("doctors/<str:doctor_id>/edit/", views.doctor_update, name="doctor_update"),
    path("doctors/<str:doctor_id>/delete/", views.doctor_delete, name="doctor_delete"),
    # Appointment management
    path("appointments/", views.appointment_list, name="appointment_list"),
    path("appointments/book/", views.appointment_create, name="appointment_create"),
    path("appointments/<str:appointment_id>/reschedule/", views.appointment_update, name="appointment_update"),
    path("appointments/<str:appointment_id>/cancel/", views.appointment_cancel, name="appointment_cancel"),
]
