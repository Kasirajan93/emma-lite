"""
EMMA-Lite - Phase 11
SQLite Appointment Database
"""

import sqlite3
from pathlib import Path


DATABASE_PATH = Path("data/emma.db")


def initialize_database():
    """Create the EMMA SQLite database and appointments table."""

    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_name TEXT NOT NULL,
            date TEXT NOT NULL,
            time TEXT NOT NULL,
            status TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()

    print("EMMA SQLite database initialized successfully.")


def add_sample_appointments():
    """Add fictional appointments for testing."""

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT COUNT(*) FROM appointments
    """)

    count = cursor.fetchone()[0]

    if count == 0:

        sample_appointments = [
            ("Test Patient 1", "2026-09-01", "10:00", "booked"),
            ("Test Patient 2", "2026-09-01", "11:00", "booked"),
            ("Test Patient 3", "2026-09-01", "15:00", "booked"),
        ]

        cursor.executemany("""
            INSERT INTO appointments
            (patient_name, date, time, status)
            VALUES (?, ?, ?, ?)
        """, sample_appointments)

        connection.commit()

        print("Sample appointments added.")

    else:
        print("Sample appointments already exist.")


def show_appointments():
    """Display appointments for testing."""

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, patient_name, date, time, status
        FROM appointments
        ORDER BY date, time
    """)

    appointments = cursor.fetchall()

    connection.close()

    print("\nAppointments:")

    for appointment in appointments:
        print(appointment)


if __name__ == "__main__":

    initialize_database()
    add_sample_appointments()
    show_appointments()