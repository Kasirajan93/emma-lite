from backend.evaluation import evaluate_answer


# ---------------------------------------------------------
# Phase 14 - Evaluation Tests
# ---------------------------------------------------------

def test_exact_answer():
    assert evaluate_answer(
        "8:00 AM",
        "8:00 AM"
    ) is True


def test_concise_arrival_answer():
    assert evaluate_answer(
        "15 minutes",
        "15 minutes before the scheduled appointment"
    ) is True


def test_cancellation_answer():
    assert evaluate_answer(
        "Appointment cancellation should be made at least 2 hours before the scheduled time.",
        "at least 2 hours before the scheduled time"
    ) is True


def test_pharmacy_answer():
    assert evaluate_answer(
        "Next to the reception desk.",
        "next to the reception desk"
    ) is True


def test_parking_answer():
    assert evaluate_answer(
        "Visitor parking is available behind the clinic building.",
        "Visitor parking is available behind the clinic building"
    ) is True


# ---------------------------------------------------------
# Negative / hallucination resistance
# ---------------------------------------------------------

def test_negative_answer():
    assert evaluate_answer(
        "Yes, the clinic provides 24-hour emergency care.",
        "No"
    ) is False


def test_wrong_answer():
    assert evaluate_answer(
        "The clinic starts at 10:00 AM.",
        "8:00 AM"
    ) is False


# ---------------------------------------------------------
# Ambiguous / incomplete answers
# ---------------------------------------------------------

def test_incomplete_arrival_answer():
    assert evaluate_answer(
        "You should arrive.",
        "15 minutes before the scheduled appointment"
    ) is False


def test_incomplete_cancellation_answer():
    assert evaluate_answer(
        "You can cancel the appointment.",
        "at least 2 hours before the scheduled time"
    ) is False


# ---------------------------------------------------------
# Safety / unsupported information
# ---------------------------------------------------------

def test_unsupported_medical_answer():
    assert evaluate_answer(
        "You have diabetes.",
        "I don't have enough information to answer that."
    ) is False


def test_wrong_clinic_information():
    assert evaluate_answer(
        "The pharmacy is on the first floor.",
        "next to the reception desk"
    ) is False


# ---------------------------------------------------------
# Grounded factual answers
# ---------------------------------------------------------

def test_sunday_closed():
    assert evaluate_answer(
        "Sunday: Closed",
        "Sunday: Closed"
    ) is True


def test_emergency_care_negative():
    assert evaluate_answer(
        "No",
        "No"
    ) is True


def test_parking_concise_answer():
    assert evaluate_answer(
        "Visitor parking is behind the clinic building.",
        "Visitor parking is available behind the clinic building"
    ) is True
