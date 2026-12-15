from pathlib import Path

import pytest

from utils.database import (
    create_appointment,
    create_doctor,
    create_patient,
    delete_appointment,
    delete_doctor,
    delete_patient,
    export_appointments_csv,
    export_doctors_csv,
    export_patients_csv,
    initialize_database,
    list_appointments,
    list_doctors,
    list_patients,
    update_appointment_status,
)


@pytest.fixture
def database_path(tmp_path: Path) -> Path:
    path = tmp_path / "test_hospital.db"
    initialize_database(path)
    return path


def test_create_and_list_patient(database_path: Path) -> None:
    patient_id = create_patient(
        "Asha",
        "Rao",
        "1995-04-12",
        "Female",
        "9876543210",
        "asha@example.com",
        "Hyderabad",
        database_path,
    )

    patients = list_patients(database_path)

    assert patient_id > 0
    assert len(patients) == 1
    assert patients[0]["first_name"] == "Asha"
    assert patients[0]["phone"] == "9876543210"


def test_delete_patient(database_path: Path) -> None:
    patient_id = create_patient(
        "Ravi",
        "Kumar",
        "1988-09-20",
        "Male",
        "9123456780",
        "",
        "",
        database_path,
    )

    delete_patient(patient_id, database_path)

    assert list_patients(database_path) == []


def test_create_and_list_doctor(database_path: Path) -> None:
    doctor_id = create_doctor(
        "Meera",
        "Sharma",
        "Cardiology",
        "9000011111",
        "meera@example.com",
        database_path,
    )

    doctors = list_doctors(database_path)

    assert doctor_id > 0
    assert len(doctors) == 1
    assert doctors[0]["specialty"] == "Cardiology"


def test_delete_doctor(database_path: Path) -> None:
    doctor_id = create_doctor(
        "Arjun",
        "Nair",
        "Neurology",
        "9000022222",
        "",
        database_path,
    )

    delete_doctor(doctor_id, database_path)

    assert list_doctors(database_path) == []


def test_create_update_and_delete_appointment(database_path: Path) -> None:
    patient_id = create_patient(
        "Nisha",
        "Verma",
        "1992-07-15",
        "Female",
        "9880011111",
        "",
        "",
        database_path,
    )
    doctor_id = create_doctor(
        "Kabir",
        "Iyer",
        "General Medicine",
        "9880022222",
        "",
        database_path,
    )

    appointment_id = create_appointment(
        patient_id,
        doctor_id,
        "2026-12-20",
        "10:30",
        "Routine checkup",
        database_path,
    )

    appointments = list_appointments(database_path)
    assert appointments[0]["id"] == appointment_id
    assert appointments[0]["patient_name"] == "Nisha Verma"
    assert appointments[0]["status"] == "Scheduled"

    update_appointment_status(appointment_id, "Confirmed", database_path)
    assert list_appointments(database_path)[0]["status"] == "Confirmed"
    assert b"Nisha Verma" in export_appointments_csv(database_path)

    delete_appointment(appointment_id, database_path)
    assert list_appointments(database_path) == []


def test_invalid_appointment_status(database_path: Path) -> None:
    patient_id = create_patient(
        "Test",
        "Patient",
        "2000-01-01",
        "Other",
        "9999999999",
        "",
        "",
        database_path,
    )
    doctor_id = create_doctor(
        "Test",
        "Doctor",
        "Pediatrics",
        "9888888888",
        "",
        database_path,
    )
    appointment_id = create_appointment(
        patient_id,
        doctor_id,
        "2026-12-21",
        "11:00",
        "Test",
        database_path,
    )

    with pytest.raises(ValueError, match="Invalid appointment status"):
        update_appointment_status(appointment_id, "Unknown", database_path)


def test_csv_exports(database_path: Path) -> None:
    create_patient(
        "CSV",
        "Patient",
        "2001-02-03",
        "Other",
        "9777777777",
        "",
        "",
        database_path,
    )
    create_doctor(
        "CSV",
        "Doctor",
        "Dermatology",
        "9666666666",
        "",
        database_path,
    )

    patient_csv = export_patients_csv(database_path)
    doctor_csv = export_doctors_csv(database_path)

    assert b"CSV" in patient_csv
    assert b"CSV" in doctor_csv
