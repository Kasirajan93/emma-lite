from backend.tools import (
    check_availability,
    book_appointment,
    cancel_appointment,
)

from backend.langgraph_qa import extract_patient_name

def test_check_available_slot():
    result = check_availability(
        "2099-01-01",
        "10:00"
    )

    assert result["available"] is True
    assert "available" in result["message"].lower()


def test_book_and_cancel_appointment():
    result = book_appointment(
        "Pytest Test Patient",
        "2099-01-02",
        "10:00"
    )

    assert result["success"] is True
    assert "appointment_id" in result

    appointment_id = result["appointment_id"]

    cancel_result = cancel_appointment(appointment_id)

    assert cancel_result["success"] is True
    assert "cancelled" in cancel_result["message"].lower()


def test_book_same_slot_twice():
    first = book_appointment(
        "Pytest Patient A",
        "2099-01-03",
        "11:00"
    )

    assert first["success"] is True

    second = book_appointment(
        "Pytest Patient B",
        "2099-01-03",
        "11:00"
    )

    assert second["success"] is False
    assert "already booked" in second["message"].lower()

    # Clean up the test appointment.
    cancel_appointment(first["appointment_id"])


def test_cancel_invalid_appointment():
    result = cancel_appointment(999999)

    assert result["success"] is False
    assert "not found" in result["message"].lower()


def test_extract_patient_name_before_on():

    question = (
        "Book an appointment for "
        "Trace Test Patient on 2026-09-10 at 11:00 AM."
    )

    patient_name = extract_patient_name(question)

    assert patient_name == "Trace Test Patient"