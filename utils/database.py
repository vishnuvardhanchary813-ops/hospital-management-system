
import sqlite3
from io import StringIO
from pathlib import Path
import csv


DATABASE_PATH = Path(__file__).resolve().parent.parent / "data" / "hospital.db"


def get_connection(database_path: Path | str = DATABASE_PATH) -> sqlite3.Connection:
    path = Path(database_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database(database_path: Path | str = DATABASE_PATH) -> None:
    with get_connection(database_path) as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS patients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                date_of_birth TEXT NOT NULL,
                gender TEXT NOT NULL,
                phone TEXT NOT NULL,
                email TEXT,
                address TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS doctors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                specialty TEXT NOT NULL,
                phone TEXT NOT NULL,
                email TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS appointments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER NOT NULL,
                doctor_id INTEGER NOT NULL,
                appointment_date TEXT NOT NULL,
                appointment_time TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Scheduled',
                reason TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (patient_id) REFERENCES patients(id),
                FOREIGN KEY (doctor_id) REFERENCES doctors(id)
            );
            """
        )


def create_patient(
    first_name: str,
    last_name: str,
    date_of_birth: str,
    gender: str,
    phone: str,
    email: str,
    address: str,
    database_path: Path | str = DATABASE_PATH,
) -> int:
    with get_connection(database_path) as connection:
        cursor = connection.execute(
            """
            INSERT INTO patients
                (first_name, last_name, date_of_birth, gender, phone, email, address)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (first_name, last_name, date_of_birth, gender, phone, email, address),
        )
        return int(cursor.lastrowid)


def list_patients(database_path: Path | str = DATABASE_PATH) -> list[dict]:
    with get_connection(database_path) as connection:
        rows = connection.execute(
            """
            SELECT id, first_name, last_name, date_of_birth, gender, phone, email, address
            FROM patients
            ORDER BY last_name, first_name
            """
        ).fetchall()
        return [dict(row) for row in rows]


def delete_patient(patient_id: int, database_path: Path | str = DATABASE_PATH) -> None:
    with get_connection(database_path) as connection:
        connection.execute("DELETE FROM patients WHERE id = ?", (patient_id,))


def create_doctor(
    first_name: str,
    last_name: str,
    specialty: str,
    phone: str,
    email: str,
    database_path: Path | str = DATABASE_PATH,
) -> int:
    with get_connection(database_path) as connection:
        cursor = connection.execute(
            """
            INSERT INTO doctors (first_name, last_name, specialty, phone, email)
            VALUES (?, ?, ?, ?, ?)
            """,
            (first_name, last_name, specialty, phone, email),
        )
        return int(cursor.lastrowid)


def list_doctors(database_path: Path | str = DATABASE_PATH) -> list[dict]:
    with get_connection(database_path) as connection:
        rows = connection.execute(
            """
            SELECT id, first_name, last_name, specialty, phone, email
            FROM doctors
            ORDER BY last_name, first_name
            """
        ).fetchall()
        return [dict(row) for row in rows]


def delete_doctor(doctor_id: int, database_path: Path | str = DATABASE_PATH) -> None:
    with get_connection(database_path) as connection:
        connection.execute("DELETE FROM doctors WHERE id = ?", (doctor_id,))


def create_appointment(
    patient_id: int,
    doctor_id: int,
    appointment_date: str,
    appointment_time: str,
    reason: str,
    database_path: Path | str = DATABASE_PATH,
) -> int:
    with get_connection(database_path) as connection:
        cursor = connection.execute(
            """
            INSERT INTO appointments
                (patient_id, doctor_id, appointment_date, appointment_time, status, reason)
            VALUES (?, ?, ?, ?, 'Scheduled', ?)
            """,
            (patient_id, doctor_id, appointment_date, appointment_time, reason),
        )
        return int(cursor.lastrowid)


def list_appointments(database_path: Path | str = DATABASE_PATH) -> list[dict]:
    with get_connection(database_path) as connection:
        rows = connection.execute(
            """
            SELECT
                a.id,
                a.appointment_date,
                a.appointment_time,
                a.status,
                a.reason,
                p.first_name || ' ' || p.last_name AS patient_name,
                'Dr. ' || d.first_name || ' ' || d.last_name AS doctor_name,
                d.specialty
            FROM appointments a
            JOIN patients p ON p.id = a.patient_id
            JOIN doctors d ON d.id = a.doctor_id
            ORDER BY a.appointment_date DESC, a.appointment_time DESC
            """
        ).fetchall()
        return [dict(row) for row in rows]


def update_appointment_status(
    appointment_id: int,
    status: str,
    database_path: Path | str = DATABASE_PATH,
) -> None:
    allowed = {"Scheduled", "Confirmed", "Completed", "Cancelled"}
    if status not in allowed:
        raise ValueError("Invalid appointment status.")
    with get_connection(database_path) as connection:
        connection.execute(
            "UPDATE appointments SET status = ? WHERE id = ?",
            (status, appointment_id),
        )


def delete_appointment(
    appointment_id: int,
    database_path: Path | str = DATABASE_PATH,
) -> None:
    with get_connection(database_path) as connection:
        connection.execute("DELETE FROM appointments WHERE id = ?", (appointment_id,))


def export_patients_csv(database_path: Path | str = DATABASE_PATH) -> bytes:
    return _records_to_csv(list_patients(database_path))


def export_doctors_csv(database_path: Path | str = DATABASE_PATH) -> bytes:
    return _records_to_csv(list_doctors(database_path))


def export_appointments_csv(database_path: Path | str = DATABASE_PATH) -> bytes:
    return _records_to_csv(list_appointments(database_path))


def _records_to_csv(records: list[dict]) -> bytes:
    if not records:
        return b""

    buffer = StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=list(records[0].keys()))
    writer.writeheader()
    writer.writerows(records)
    return buffer.getvalue().encode("utf-8")
