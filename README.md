# Hospital Management System

A Streamlit-based hospital management application using SQLite.

## Phase plan

1. Project foundation and database setup
2. Patient and doctor management
3. Appointment workflow and dashboard
4. Reporting, testing, and deployment preparation

## Run

```powershell
py -3 -m pip install -r requirements.txt
py -3 -m streamlit run streamlit_app.py
```

The app uses SQLite at `data/hospital.db`. The database is created
automatically on startup.

## Test

```powershell
py -3 -m pytest -q
```

## Features

- Patient registration, search, listing, deletion, and CSV export
- Doctor registration, search, listing, deletion, and CSV export
- Appointment scheduling, status updates, deletion, search, and CSV export
- Operational dashboard with patient, doctor, appointment, status, and specialty metrics

## CSV files

Starter CSV schemas are stored in `data/`:

- `data/patients.csv`
- `data/doctors.csv`
- `data/appointments.csv`

Patient, doctor, appointment, and operational reports can also be downloaded
from their respective Streamlit pages.
