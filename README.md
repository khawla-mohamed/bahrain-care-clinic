# Bahrain Care Clinic – Appointment Booking System

IT7405 project. A web application for managing the patients, doctors and appointments of a clinic.

- **Front end:** Bootstrap, HTML and CSS (Django template language)
- **Server side:** Django 6.0
- **Database:** MongoDB (database name: `clinic_db`), connected with `django-mongodb-backend`

## Functionalities

1. **Patient management:** add, search, edit and delete patients.
2. **Doctor management:** add, search, edit and delete doctors, with working days and availability.
3. **Appointment management:** book, filter, reschedule and cancel appointments, with validation that prevents double booking.
4. **Django admin site:** list, search, filter, add, change and delete the records.

## Requirements

- Windows with a command prompt (the commands below are written for Windows)
- Python 3.13
- MongoDB Community Server running on `localhost:27017`
- `mongosh` or MongoDB Compass (to create the indexes in step 4)

## How to run

Open the command prompt in the folder where you want to work.

**1. Download the project**

```
git clone https://github.com/khawla-mohamed/bahrain-care-clinic.git
cd bahrain-care-clinic
```

(or download the ZIP from GitHub, extract it and open the extracted folder in the command prompt)

**2. Create and activate the virtual environment**

```
py -3.13 -m venv venv
venv\Scripts\activate
```

The prompt must start with `(venv)`.

**3. Install the packages**

```
pip install -r requirements.txt
```

**4. Create the indexes in the database** (open `mongosh` and run the commands)

```
use clinic_db
db.patients.createIndex({ patient_id: 1 }, { unique: true })
db.appointments.createIndex(
  { doctor_id: 1, appointment_date: 1, appointment_time: 1 },
  { unique: true, partialFilterExpression: { status: "Scheduled" } }
)
```

**5. Apply the migrations and create the administrator account**

```
python manage.py migrate
python manage.py createsuperuser
```

**6. Start the server**

```
python manage.py runserver
```

**7. Open the application**

| Page | Address |
|---|---|
| Application (home page) | http://127.0.0.1:8000/ |
| Django admin site | http://127.0.0.1:8000/admin/ |

The database is empty on a new computer: add doctors and patients first, then book appointments.

## Project structure

| File or folder | Content |
|---|---|
| `manage.py` | Command-line utility of the project |
| `bahrain_care_project/` | Project package: `settings.py`, `urls.py` |
| `clinic/` | Application: `models.py`, `views.py`, `forms.py`, `admin.py`, `urls.py`, migrations and HTML templates |
| `mongo_migrations/` | MongoDB-specific migrations of the built-in Django apps |
| `requirements.txt` | Packages and versions needed to run the project |
