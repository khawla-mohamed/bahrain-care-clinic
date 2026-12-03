import datetime

from django import forms
from django.core.exceptions import ValidationError

from .models import Appointment, Doctor, Patient

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
DAY_CHOICES = [(day, day) for day in ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]]
TIME_SLOTS = [(f"{h:02d}:{m:02d}", f"{h:02d}:{m:02d}") for h in range(8, 18) for m in (0, 30)]


class BootstrapMixin:
    """Adds Bootstrap CSS classes to every widget of a form."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, (forms.CheckboxSelectMultiple, forms.CheckboxInput)):
                widget.attrs["class"] = "form-check-input"
            elif isinstance(widget, forms.Select):
                widget.attrs["class"] = "form-select"
            else:
                widget.attrs["class"] = "form-control"


class PatientForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Patient
        fields = ["name", "age", "gender", "phone", "city", "country", "record_status"]

    def clean_phone(self):
        phone = self.cleaned_data["phone"].strip()
        digits = phone.replace("+", "").replace(" ", "")
        if not digits.isdigit() or len(digits) < 8:
            raise ValidationError("Enter a valid phone number (at least 8 digits).")
        return phone


class DoctorForm(BootstrapMixin, forms.ModelForm):
    working_days = forms.MultipleChoiceField(
        choices=DAY_CHOICES, widget=forms.CheckboxSelectMultiple, required=False
    )

    class Meta:
        model = Doctor
        fields = ["name", "specialty", "phone", "city", "country", "working_days", "availability_status"]

    def clean_phone(self):
        phone = self.cleaned_data["phone"].strip()
        digits = phone.replace("+", "").replace(" ", "")
        if not digits.isdigit() or len(digits) < 8:
            raise ValidationError("Enter a valid phone number (at least 8 digits).")
        return phone


class AppointmentForm(BootstrapMixin, forms.ModelForm):
    patient_id = forms.ChoiceField(label="Patient")
    doctor_id = forms.ChoiceField(label="Doctor")
    appointment_date = forms.DateField(
        label="Date", widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")
    )
    appointment_time = forms.ChoiceField(label="Time", choices=TIME_SLOTS)

    class Meta:
        model = Appointment
        fields = ["patient_id", "doctor_id", "appointment_date", "appointment_time", "status"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["patient_id"].choices = [
            (p.patient_id, f"{p.patient_id} - {p.name}") for p in Patient.objects.all()
        ]
        self.fields["doctor_id"].choices = [
            (d.doctor_id, f"{d.doctor_id} - {d.name} ({d.specialty})") for d in Doctor.objects.all()
        ]
        if not self.instance.pk:
            # A new appointment is always created as "Scheduled".
            del self.fields["status"]

    def clean(self):
        cleaned = super().clean()
        doctor_id = cleaned.get("doctor_id")
        date = cleaned.get("appointment_date")
        time = cleaned.get("appointment_time")
        status = cleaned.get("status", "Scheduled")
        if not (doctor_id and date and time) or status != "Scheduled":
            return cleaned

        if not self.instance.pk and date < datetime.date.today():
            raise ValidationError("The appointment date cannot be in the past.")

        doctor = Doctor.objects.filter(doctor_id=doctor_id).first()
        if doctor:
            if doctor.availability_status == "Unavailable":
                raise ValidationError(f"{doctor.name} is currently unavailable.")
            day = WEEKDAYS[date.weekday()]
            if doctor.working_days and day not in doctor.working_days:
                raise ValidationError(
                    f"{doctor.name} does not work on {day}. Working days: {', '.join(doctor.working_days)}."
                )

        clash = Appointment.objects.filter(
            doctor_id=doctor_id, appointment_date=date, appointment_time=time, status="Scheduled"
        )
        if self.instance.pk:
            clash = clash.exclude(pk=self.instance.pk)
        if clash.exists():
            raise ValidationError(
                "Double booking: this doctor already has a scheduled appointment at that date and time."
            )
        return cleaned
