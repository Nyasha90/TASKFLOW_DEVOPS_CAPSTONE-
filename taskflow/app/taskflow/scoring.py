"""Smart priority engine - the unique feature of TaskFlow.

Every task gets an *urgency* (derived automatically from its due date) and an
*importance* (chosen by the user, 1-5).  Together they produce a priority
score and place the task in an Eisenhower quadrant, so the user never has to
re-prioritise by hand as deadlines approach.
"""
from datetime import date

QUADRANT_LABELS = {
    "Q1": "Do first",
    "Q2": "Schedule",
    "Q3": "Quick win / delegate",
    "Q4": "Later",
}


def urgency(due: date | None, today: date | None = None) -> int:
    """Return urgency 1-5 from the due date (5 = overdue)."""
    if due is None:
        return 1
    today = today or date.today()
    days = (due - today).days
    if days < 0:
        return 5
    if days <= 1:
        return 4
    if days <= 3:
        return 3
    if days <= 7:
        return 2
    return 1


def priority_score(importance: int, due: date | None, today: date | None = None) -> int:
    return importance * 2 + urgency(due, today) * 3


def quadrant(importance: int, due: date | None, today: date | None = None) -> str:
    important = importance >= 4
    urgent = urgency(due, today) >= 4
    if important and urgent:
        return "Q1"
    if important:
        return "Q2"
    if urgent:
        return "Q3"
    return "Q4"
