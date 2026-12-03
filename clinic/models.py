from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django_mongodb_backend.fields import ArrayField


def next_code(model, field, prefix):
    """Create the next ID, for example P007 after P006."""
    numbers = []
    for value in model.objects.values_list(field, flat=True):
        if value and value.startswith(prefix) and value[len(prefix):].isdigit():
            numbers.append(int(value[len(prefix):]))
    return f"{prefix}{max(numbers, default=0) + 1:03d}"


class Patient(models.Model):
    GENDERS = [("Male", "Male"), ("Female", "Female")]

    patient_id = models.CharField(max_length=20, unique=True, editable=False, blank=True)
    name = models.CharField(max_length=100)
    age = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(120)])
    gender = models.CharField(max_length=10, choices=GENDERS)
    phone = models.CharField(max_length=20)
    city = models.CharField(max_length=50)
    country = models.CharField(max_length=50, default="Bahrain", null=True, blank=True)
    record_status = models.CharField(max_length=20, default="Active", null=True, blank=True)

    class Meta:
        db_table = "patients"
        managed = False
        ordering = ["patient_id"]

    def save(self, *args, **kwargs):
        if not self.patient_id:
            self.patient_id = next_code(Patient, "patient_id", "P")
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.patient_id} - {self.name}"


class Doctor(models.Model):
    STATUSES = [("Available", "Available"), ("Unavailable", "Unavailable")]

    doctor_id = models.CharField(max_length=20, unique=True, editable=False, blank=True)
    name = models.CharField(max_length=100)
    specialty = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)
    city = models.CharField(max_length=50)
    country = models.CharField(max_length=50, default="Bahrain", null=True, blank=True)
    working_days = ArrayField(models.CharField(max_length=10), null=True, blank=True)
    availability_status = models.CharField(max_length=20, choices=STATUSES, default="Available", null=True, blank=True)

    class Meta:
        db_table = "doctors"
        managed = False
        ordering = ["doctor_id"]

    def save(self, *args, **kwargs):
        if not self.doctor_id:
            self.doctor_id = next_code(Doctor, "doctor_id", "D")
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.doctor_id} - {self.name}"


class Appointment(models.Model):
    STATUSES = [("Scheduled", "Scheduled"), ("Cancelled", "Cancelled")]

    appointment_id = models.CharField(max_length=20, unique=True, editable=False, blank=True)
    patient_id = models.CharField(max_length=20)
    doctor_id = models.CharField(max_length=20)
    appointment_date = models.DateField()
    appointment_time = models.CharField(max_length=5)
    status = models.CharField(max_length=20, choices=STATUSES, default="Scheduled")

    class Meta:
        db_table = "appointments"
        managed = False
        ordering = ["appointment_date", "appointment_time"]

    def save(self, *args, **kwargs):
        if not self.appointment_id:
            self.appointment_id = next_code(Appointment, "appointment_id", "A")
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.appointment_id} ({self.patient_id} / {self.doctor_id})"