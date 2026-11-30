from datetime import date, timedelta

from taskflow.scoring import priority_score, quadrant, urgency

TODAY = date(2026, 1, 15)


def test_urgency_levels():
    assert urgency(None, TODAY) == 1
    assert urgency(TODAY - timedelta(days=1), TODAY) == 5
    assert urgency(TODAY, TODAY) == 4
    assert urgency(TODAY + timedelta(days=3), TODAY) == 3
    assert urgency(TODAY + timedelta(days=7), TODAY) == 2
    assert urgency(TODAY + timedelta(days=30), TODAY) == 1


def test_quadrants():
    soon = TODAY + timedelta(days=1)
    later = TODAY + timedelta(days=30)
    assert quadrant(5, soon, TODAY) == "Q1"
    assert quadrant(5, later, TODAY) == "Q2"
    assert quadrant(2, soon, TODAY) == "Q3"
    assert quadrant(2, later, TODAY) == "Q4"


def test_score_orders_overdue_important_first():
    overdue = priority_score(5, TODAY - timedelta(days=2), TODAY)
    relaxed = priority_score(5, TODAY + timedelta(days=30), TODAY)
    assert overdue > relaxed
