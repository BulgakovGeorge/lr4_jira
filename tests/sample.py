"""Тестовые задачи в формате JIRA."""


def date(day):
    return f"2026-01-{day:02d}T00:00:00.000+0000"


def issue(changes=(), status="Closed", hours=2):
    """changes: [(день января, из статуса, в статус)]; задача создана 1 января."""
    histories = [{"created": date(day),
                  "items": [{"field": "status", "fromString": source, "toString": target}]}
                 for day, source, target in changes]
    author = {"displayName": "Анна"}
    return {"key": "DEMO-1", "changelog": {"histories": histories},
            "fields": {"created": date(1), "resolutiondate": None,
                       "status": {"name": status}, "priority": {"name": "Major"},
                       "assignee": author, "reporter": author,
                       "worklog": {"total": 1, "worklogs": [
                           {"author": author, "timeSpentSeconds": hours * 3600}]}}}
