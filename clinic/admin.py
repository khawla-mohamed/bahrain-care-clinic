from django.contrib import admin

from .models import Appointment, Doctor, Patient


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ("patient_id", "name", "age", "gender", "phone", "city", "record_status")
    search_fields = ("patient_id", "name", "phone")
    list_filter = ("gender",)
    readonly_fields = ("patient_id",)


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ("doctor_id", "name", "specialty", "phone", "city", "availability_status")
    search_fields = ("doctor_id", "name", "specialty")
    list_filter = ("availability_status",)
    readonly_fields = ("doctor_id",)


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ("appointment_id", "patient_id", "doctor_id", "appointment_date", "appointment_time", "status")
    search_fields = ("appointment_id", "patient_id", "doctor_id")
    list_filter = ("status",)
    readonly_fields = ("appointment_id",)
