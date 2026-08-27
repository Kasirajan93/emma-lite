"""
EMMA-Lite - Phase 11
Appointment Tools
"""

import sqlite3
from .database import DATABASE_PATH


def check_availability(date, time):
    """
    Check whether a specific appointment slot is available.
    """

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id
        FROM appointments
        WHERE date = ?
        AND time = ?
        AND status = 'booked'
    """, (date, time))

    appointment = cursor.fetchone()

    connection.close()

    if appointment:
        return {
            "available": False,
            "message": "The appointment slot is already booked."
        }

    return {
        "available": True,
        "message": "The appointment slot is available."
    }


def book_appointment(patient_name, date, time):
    """
    Book an appointment if the requested slot is available.
    """

    availability = check_availability(date, time)

    if not availability["available"]:
        return {
            "success": False,
            "message": "The appointment slot is already booked."
        }

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO appointments
        (patient_name, date, time, status)
        VALUES (?, ?, ?, ?)
    """, (patient_name, date, time, "booked"))

    appointment_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return {
        "success": True,
        "appointment_id": appointment_id,
        "message": "Appointment booked successfully."
    }


def cancel_appointment(appointment_id):
    """
    Cancel an existing booked appointment.
    """

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id
        FROM appointments
        WHERE id = ?
        AND status = 'booked'
    """, (appointment_id,))

    appointment = cursor.fetchone()

    if not appointment:
        connection.close()

        return {
            "success": False,
            "message": "Appointment not found or already cancelled."
        }

    cursor.execute("""
        UPDATE appointments
        SET status = 'cancelled'
        WHERE id = ?
    """, (appointment_id,))

    connection.commit()
    connection.close()

    return {
        "success": True,
        "message": "Appointment cancelled successfully."
    }


if __name__ == "__main__":

    print("Availability test:")
    print(check_availability("2026-09-01", "10:00"))

    print("\nBooking available slot:")
    print(
        book_appointment(
            "Test Patient 4",
            "2026-09-01",
            "12:00"
        )
    )

    print("\nBooking already occupied slot:")
    print(
        book_appointment(
            "Test Patient 5",
            "2026-09-01",
            "10:00"
        )
    )

    print("\nCancel appointment:")
    print(cancel_appointment(4))

    print("\nCancel same appointment again:")
    print(cancel_appointment(4))

    print("\nCancel invalid appointment:")
    print(cancel_appointment(999))