import datetime

from django.contrib import messages
from django.db import IntegrityError
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import AppointmentForm, DoctorForm, PatientForm
from .models import Appointment, Doctor, Patient


def attach_names(appointments):
    """Add patient_name and doctor_name to each appointment for display."""
    patients = {p.patient_id: p.name for p in Patient.objects.all()}
    doctors = {d.doctor_id: d.name for d in Doctor.objects.all()}
    for appointment in appointments:
        appointment.patient_name = patients.get(appointment.patient_id, appointment.patient_id)
        appointment.doctor_name = doctors.get(appointment.doctor_id, appointment.doctor_id)
    return appointments


def home(request):
    today = datetime.date.today()
    upcoming = list(
        Appointment.objects.filter(status="Scheduled", appointment_date__gte=today)[:5]
    )
    context = {
        "patient_count": Patient.objects.count(),
        "doctor_count": Doctor.objects.count(),
        "scheduled_count": Appointment.objects.filter(status="Scheduled").count(),
        "cancelled_count": Appointment.objects.filter(status="Cancelled").count(),
        "upcoming": attach_names(upcoming),
    }
    return render(request, "clinic/home.html", context)


# ---------------------------------------------------------------- Patients
def patient_list(request):
    query = request.GET.get("q", "").strip()
    patients = Patient.objects.all()
    if query:
        patients = patients.filter(
            Q(name__icontains=query) | Q(patient_id__icontains=query) | Q(phone__icontains=query)
        )
    return render(request, "clinic/patient_list.html", {"patients": patients, "query": query})


def patient_create(request):
    form = PatientForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        patient = form.save()
        messages.success(request, f"Patient {patient.name} ({patient.patient_id}) was added.")
        return redirect("patient_list")
    return render(request, "clinic/patient_form.html", {"form": form, "title": "Add Patient"})


def patient_update(request, patient_id):
    patient = get_object_or_404(Patient, patient_id=patient_id)
    form = PatientForm(request.POST or None, instance=patient)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, f"Patient {patient.name} ({patient.patient_id}) was updated.")
        return redirect("patient_list")
    return render(
        request, "clinic/patient_form.html", {"form": form, "title": f"Edit Patient {patient.patient_id}"}
    )


def patient_delete(request, patient_id):
    patient = get_object_or_404(Patient, patient_id=patient_id)
    blocked = Appointment.objects.filter(patient_id=patient.patient_id, status="Scheduled").exists()
    if request.method == "POST":
        if blocked:
            messages.error(request, "This patient has scheduled appointments and cannot be deleted.")
        else:
            patient.delete()
            messages.success(request, f"Patient {patient.name} ({patient.patient_id}) was deleted.")
        return redirect("patient_list")
    context = {
        "title": "Delete Patient",
        "message": f"Are you sure you want to delete patient {patient.name} ({patient.patient_id})?",
        "blocked_message": "This patient has scheduled appointments. Cancel them first.",
        "blocked": blocked,
        "confirm_label": "Delete",
        "back_url": "patient_list",
    }
    return render(request, "clinic/confirm.html", context)


# ----------------------------------------------------------------- Doctors
def doctor_list(request):
    query = request.GET.get("q", "").strip()
    doctors = Doctor.objects.all()
    if query:
        doctors = doctors.filter(
            Q(name__icontains=query) | Q(specialty__icontains=query) | Q(doctor_id__icontains=query)
        )
    return render(request, "clinic/doctor_list.html", {"doctors": doctors, "query": query})


def doctor_create(request):
    form = DoctorForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        doctor = form.save()
        messages.success(request, f"{doctor.name} ({doctor.doctor_id}) was added.")
        return redirect("doctor_list")
    return render(request, "clinic/doctor_form.html", {"form": form, "title": "Add Doctor"})


def doctor_update(request, doctor_id):
    doctor = get_object_or_404(Doctor, doctor_id=doctor_id)
    form = DoctorForm(request.POST or None, instance=doctor)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, f"{doctor.name} ({doctor.doctor_id}) was updated.")
        return redirect("doctor_list")
    return render(
        request, "clinic/doctor_form.html", {"form": form, "title": f"Edit Doctor {doctor.doctor_id}"}
    )


def doctor_delete(request, doctor_id):
    doctor = get_object_or_404(Doctor, doctor_id=doctor_id)
    blocked = Appointment.objects.filter(doctor_id=doctor.doctor_id, status="Scheduled").exists()
    if request.method == "POST":
        if blocked:
            messages.error(request, "This doctor has scheduled appointments and cannot be deleted.")
        else:
            doctor.delete()
            messages.success(request, f"{doctor.name} ({doctor.doctor_id}) was deleted.")
        return redirect("doctor_list")
    context = {
        "title": "Delete Doctor",
        "message": f"Are you sure you want to delete {doctor.name} ({doctor.doctor_id})?",
        "blocked_message": "This doctor has scheduled appointments. Cancel or move them first.",
        "blocked": blocked,
        "confirm_label": "Delete",
        "back_url": "doctor_list",
    }
    return render(request, "clinic/confirm.html", context)


# ------------------------------------------------------------ Appointments
def appointment_list(request):
    doctor_id = request.GET.get("doctor", "")
    date_text = request.GET.get("date", "")
    status = request.GET.get("status", "")
    appointments = Appointment.objects.all()
    if doctor_id:
        appointments = appointments.filter(doctor_id=doctor_id)
    if status:
        appointments = appointments.filter(status=status)
    if date_text:
        try:
            appointments = appointments.filter(appointment_date=datetime.date.fromisoformat(date_text))
        except ValueError:
            messages.error(request, "Invalid date filter.")
    context = {
        "appointments": attach_names(list(appointments)),
        "doctors": Doctor.objects.all(),
        "selected_doctor": doctor_id,
        "selected_date": date_text,
        "selected_status": status,
    }
    return render(request, "clinic/appointment_list.html", context)


def appointment_create(request):
    form = AppointmentForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            appointment = form.save()
        except IntegrityError:
            form.add_error(None, "This doctor already has a scheduled appointment at that date and time.")
        else:
            messages.success(request, f"Appointment {appointment.appointment_id} was booked.")
            return redirect("appointment_list")
    return render(request, "clinic/appointment_form.html", {"form": form, "title": "Book Appointment"})


def appointment_update(request, appointment_id):
    appointment = get_object_or_404(Appointment, appointment_id=appointment_id)
    form = AppointmentForm(request.POST or None, instance=appointment)
    if request.method == "POST" and form.is_valid():
        try:
            form.save()
        except IntegrityError:
            form.add_error(None, "This doctor already has a scheduled appointment at that date and time.")
        else:
            messages.success(request, f"Appointment {appointment.appointment_id} was updated.")
            return redirect("appointment_list")
    return render(
        request,
        "clinic/appointment_form.html",
        {"form": form, "title": f"Reschedule Appointment {appointment.appointment_id}"},
    )


def appointment_cancel(request, appointment_id):
    appointment = get_object_or_404(Appointment, appointment_id=appointment_id)
    if request.method == "POST":
        appointment.status = "Cancelled"
        appointment.save()
        messages.success(request, f"Appointment {appointment.appointment_id} was cancelled.")
        return redirect("appointment_list")
    context = {
        "title": "Cancel Appointment",
        "message": f"Cancel appointment {appointment.appointment_id} on {appointment.appointment_date} at {appointment.appointment_time}?",
        "blocked": False,
        "confirm_label": "Cancel appointment",
        "back_url": "appointment_list",
    }
    return render(request, "clinic/confirm.html", context)
