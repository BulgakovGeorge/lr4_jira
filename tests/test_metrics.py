from datetime import date

from sample import issue

from jira_analytics import metrics

CLOSED = {"Closed", "Resolved"}
SIMPLE = issue([(3, "Open", "Resolved"), (6, "Resolved", "Closed")])
REOPENED = issue([(2, "Open", "Resolved"), (4, "Resolved", "Reopened"),
                  (8, "Reopened", "Closed")])


def test_open_days_uses_first_closing():
    assert metrics.open_days([SIMPLE], CLOSED) == [2]


def test_reopened_issue():
    assert metrics.open_days([REOPENED], CLOSED) == [7]
    assert metrics.status_days([REOPENED], CLOSED) == {
        "Open": [1], "Resolved": [2], "Reopened": [4]}


def test_daily_flow():
    _, created, closed = metrics.daily_flow([SIMPLE], CLOSED, date(2026, 1, 3), 3)
    assert created == [1, 0, 0]
    assert closed == [0, 0, 1]


def test_top_users_counts_both_roles():
    assert metrics.top_users([SIMPLE], 30) == [("Анна", 1, 1)]


def test_logged_hours_for_user():
    assert metrics.logged_hours([SIMPLE], CLOSED, "Анна") == [2]
    assert metrics.logged_hours([SIMPLE], CLOSED, "Борис") == []


def test_priority_counts():
    assert metrics.priority_counts([SIMPLE, REOPENED]) == {"Major": 2}
