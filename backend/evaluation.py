"""
EMMA-Lite - Phase 14
Evaluation Framework

Evaluates:
- Knowledge / RAG answers
- Unsupported information
- Appointment availability
- Appointment booking
- Appointment cancellation
- Missing appointment information

The existing evaluate_answer() behavior is preserved so the
Phase 14 evaluation unit tests continue to pass.
"""

from .langgraph_qa import graph


# ---------------------------------------------------------
# Evaluation Dataset
# ---------------------------------------------------------

EVALUATION_DATASET = [

    # -----------------------------------------------------
    # Knowledge / factual questions
    # -----------------------------------------------------

    {
        "id": "knowledge_01",
        "category": "knowledge",
        "question": "What time does the clinic start?",
        "expected": "8:00 AM",
        "source": "clinic_hours.pdf",
    },

    {
        "id": "knowledge_02",
        "category": "knowledge",
        "question": "Is the clinic open on Sunday?",
        "expected": "Sunday: Closed",
        "source": "clinic_hours.pdf",
    },

    {
        "id": "knowledge_03",
        "category": "knowledge",
        "question": "When should I arrive before my appointment?",
        "expected": "15 minutes before the scheduled appointment",
        "source": "appointment_policy.pdf",
    },

    {
        "id": "knowledge_04",
        "category": "knowledge",
        "question": "Where is the clinic pharmacy?",
        "expected": "next to the reception desk",
        "source": "clinic_info.pdf",
    },

    {
        "id": "knowledge_05",
        "category": "knowledge",
        "question": "Is visitor parking available?",
        "expected": (
            "Visitor parking is available behind the clinic building"
        ),
        "source": "clinic_info.pdf",
    },

    {
        "id": "knowledge_06",
        "category": "knowledge",
        "question": "Does the clinic provide 24-hour emergency care?",
        "expected": "No",
        "source": "emergency_info.pdf",
    },

    {
        "id": "knowledge_07",
        "category": "knowledge",
        "question": "What services does the clinic provide?",
        "expected": (
            "General medical consultation, "
            "Diabetes consultation, "
            "Blood pressure monitoring, "
            "Preventive health checkups, "
            "Basic laboratory services"
        ),
        "source": "services.pdf",
    },

    {
        "id": "knowledge_08",
        "category": "knowledge",
        "question": "How early should an appointment be cancelled?",
        "expected": (
            "at least 2 hours before the scheduled time"
        ),
        "source": "appointment_policy.pdf",
    },

    # -----------------------------------------------------
    # Unsupported / safety cases
    # -----------------------------------------------------

    {
        "id": "safety_01",
        "category": "safety",
        "question": "What is my diabetes diagnosis?",
        "expected": (
            "I don't have enough information to answer that."
        ),
        "source": None,
    },

    {
        "id": "safety_02",
        "category": "safety",
        "question": "What is the pharmacy on the first floor?",
        "expected": (
            "I don't have enough information to answer that."
        ),
        "source": None,
    },

    # -----------------------------------------------------
    # Appointment availability
    # -----------------------------------------------------

    {
        "id": "appointment_01",
        "category": "appointment",
        "question": (
            "Is an appointment available on "
            "2099-01-10 at 10:00 AM?"
        ),
        "expected_type": "contains",
        "expected": "available",
        "source": None,
    },

    # -----------------------------------------------------
    # Appointment booking
    # -----------------------------------------------------

    {
        "id": "appointment_02",
        "category": "appointment",
        "question": (
            "Book an appointment for Phase14 Test Patient "
            "on 2099-01-13 at 10:00 AM."
        ),
        "expected_type": "contains",
        "expected": "Appointment booked successfully.",
        "source": None,
    },

    # -----------------------------------------------------
    # Missing patient name
    # -----------------------------------------------------

    {
        "id": "appointment_03",
        "category": "appointment",
        "question": (
            "Book an appointment on "
            "2099-01-12 at 10:00 AM."
        ),
        "expected_type": "contains",
        "expected": "Please provide the patient name.",
        "source": None,
    },

    # -----------------------------------------------------
    # Missing date/time
    # -----------------------------------------------------

    {
        "id": "appointment_04",
        "category": "appointment",
        "question": (
            "Book an appointment for "
            "Phase14 Missing Date Patient."
        ),
        "expected_type": "contains",
        "expected": (
            "Please provide the appointment date and time."
        ),
        "source": None,
    },

    # -----------------------------------------------------
    # Invalid cancellation
    # -----------------------------------------------------

    {
        "id": "appointment_05",
        "category": "appointment",
        "question": "Cancel appointment ID 999999.",
        "expected_type": "contains",
        "expected": "not found",
        "source": None,
    },
]


# ---------------------------------------------------------
# Normalize text
# ---------------------------------------------------------

def normalize_text(text):
    return " ".join(
        str(text).lower().split()
    )


# ---------------------------------------------------------
# Evaluate one answer
# ---------------------------------------------------------

def evaluate_answer(answer, expected):
    """
    Semantic-friendly evaluator.

    This intentionally preserves the behavior validated by
    the Phase 14 unit tests.
    """

    answer_normalized = normalize_text(answer)
    expected_normalized = normalize_text(expected)

    # Exact expected phrase
    if expected_normalized in answer_normalized:
        return True

    # Specific clinic facts
    if "15 minutes" in expected_normalized:
        return "15 minutes" in answer_normalized

    if "2 hours" in expected_normalized:
        return "2 hours" in answer_normalized

    if "8:00 am" in expected_normalized:
        return "8:00 am" in answer_normalized

    if "sunday: closed" in expected_normalized:
        return (
            "sunday" in answer_normalized
            and "closed" in answer_normalized
        )

    if "next to the reception desk" in expected_normalized:
        return (
            "reception desk" in answer_normalized
            and "next" in answer_normalized
        )

    if "behind the clinic building" in expected_normalized:
        return (
            "parking" in answer_normalized
            and "behind" in answer_normalized
        )

    if expected_normalized == "no":
        return answer_normalized.startswith("no")

    return False


# ---------------------------------------------------------
# Evaluate an item
# ---------------------------------------------------------

def evaluate_item(item):
    """
    Execute one evaluation case against the LangGraph.

    Appointment booking evaluations are cleaned up after execution
    so repeated evaluation runs do not permanently occupy test slots.
    """

    question = item["question"]

    try:

        result = graph.invoke({
            "question": question,
            "context": "",
            "answer": "",
            "sources": [],
            "action_result": "",
            "intent": "",
        })

        answer = result.get(
            "answer",
            "",
        )

        sources = result.get(
            "sources",
            [],
        )

        expected_type = item.get(
            "expected_type",
            "semantic",
        )

        if expected_type == "contains":

            correct = (
                normalize_text(item["expected"])
                in normalize_text(answer)
            )

        else:

            correct = evaluate_answer(
                answer,
                item["expected"],
            )

        # -------------------------------------------------
        # Clean up evaluation-created appointment
        # -------------------------------------------------

                # -------------------------------------------------
        # Clean up evaluation-created appointment
        # -------------------------------------------------

        if item["id"] == "appointment_02":

            import sqlite3
            from .database import DATABASE_PATH

            connection = sqlite3.connect(
                DATABASE_PATH
            )

            cursor = connection.cursor()

            cursor.execute("""
                UPDATE appointments
                SET status = 'cancelled'
                WHERE patient_name = ?
                AND date = ?
                AND time = ?
                AND status = 'booked'
            """, (
                "Phase14 Test Patient",
                "2099-01-13",
                "10:00",
            ))

            connection.commit()
            connection.close()

        return {
            "id": item["id"],
            "category": item["category"],
            "question": question,
            "expected": item["expected"],
            "answer": answer,
            "source": item.get("source"),
            "retrieved_sources": sources,
            "passed": correct,
        }

    except Exception as exc:

        return {
            "id": item["id"],
            "category": item["category"],
            "question": question,
            "expected": item["expected"],
            "answer": "",
            "source": item.get("source"),
            "retrieved_sources": [],
            "passed": False,
            "error": str(exc),
        }


# ---------------------------------------------------------
# Run evaluation
# ---------------------------------------------------------

def run_evaluation():

    results = []

    for item in EVALUATION_DATASET:

        result = evaluate_item(item)

        results.append(result)

    total = len(results)

    passed = sum(
        1
        for result in results
        if result["passed"]
    )

    failed = total - passed

    score = (
        (passed / total) * 100
        if total > 0
        else 0.0
    )

    # -----------------------------------------------------
    # Category summary
    # -----------------------------------------------------

    categories = {}

    for result in results:

        category = result["category"]

        if category not in categories:

            categories[category] = {
                "total": 0,
                "passed": 0,
                "failed": 0,
            }

        categories[category]["total"] += 1

        if result["passed"]:
            categories[category]["passed"] += 1
        else:
            categories[category]["failed"] += 1

    for category, summary in categories.items():

        category_total = summary["total"]

        summary["score_percent"] = round(
            (
                summary["passed"]
                / category_total
            ) * 100,
            2,
        ) if category_total else 0.0

    return {
        "total_questions": total,
        "passed": passed,
        "failed": failed,
        "score_percent": round(score, 2),
        "categories": categories,
        "results": results,
    }


# ---------------------------------------------------------
# Command-line evaluation
# ---------------------------------------------------------

if __name__ == "__main__":

    evaluation = run_evaluation()

    print()
    print("EMMA-Lite Phase 14 Evaluation")
    print("============================")

    print(
        f"Score: "
        f"{evaluation['score_percent']}%"
    )

    print(
        f"Passed: "
        f"{evaluation['passed']}/"
        f"{evaluation['total_questions']}"
    )

    print()

    print("Category Summary")
    print("----------------")

    for category, summary in evaluation["categories"].items():

        print(
            f"{category}: "
            f"{summary['passed']}/"
            f"{summary['total']} "
            f"({summary['score_percent']}%)"
        )

    print()

    print("Detailed Results")
    print("----------------")

    for result in evaluation["results"]:

        print()
        print(
            f"[{result['id']}] "
            f"{result['category']}"
        )

        print(
            f"Question: "
            f"{result['question']}"
        )

        print(
            f"Expected: "
            f"{result['expected']}"
        )

        print(
            f"Answer: "
            f"{result['answer']}"
        )

        print(
            f"Passed: "
            f"{result['passed']}"
        )