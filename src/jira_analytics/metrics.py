"""Расчёт данных для графиков по задачам в формате JSON из JIRA."""

from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone

DAY = 86400


def parse_date(text):
    """Переводит дату JIRA в datetime (UTC)."""
    return datetime.strptime(text, "%Y-%m-%dT%H:%M:%S.%f%z").astimezone(timezone.utc)


def status_changes(issue):
    """Список переходов (время, из статуса, в статус) по порядку."""
    histories = issue.get("changelog", {}).get("histories", [])
    return sorted((parse_date(history["created"]), item["fromString"], item["toString"])
                  for history in histories
                  for item in history["items"] if item["field"] == "status")


def closed_date(issue, closed_statuses):
    """Дата закрытия задачи или None, если задача не закрыта."""
    fields = issue["fields"]
    if fields["status"]["name"] not in closed_statuses:
        return None
    closed = None
    for moment, _, target in status_changes(issue):
        if target not in closed_statuses:
            closed = None  # задачу переоткрыли
        elif closed is None:
            closed = moment  # Resolved -> Closed дату не сдвигает
    if closed is None and fields.get("resolutiondate"):
        closed = parse_date(fields["resolutiondate"])
    return closed


def open_days(issues, closed_statuses):
    """Сколько дней каждая закрытая задача была открыта."""
    result = []
    for issue in issues:
        closed = closed_date(issue, closed_statuses)
        if closed:
            created = parse_date(issue["fields"]["created"])
            result.append((closed - created).total_seconds() / DAY)
    return result


def status_days(issues, closed_statuses):
    """{статус: [дни по каждой закрытой задаче]} до момента закрытия."""
    result = defaultdict(list)
    for issue in issues:
        closed = closed_date(issue, closed_statuses)
        if not closed:
            continue
        spent = defaultdict(float)
        start = parse_date(issue["fields"]["created"])
        for moment, source, _ in status_changes(issue):
            if moment > closed:
                break
            spent[source] += (moment - start).total_seconds() / DAY
            start = moment
        for status, days in spent.items():
            result[status].append(days)
    return dict(result)


def daily_flow(issues, closed_statuses, last_day, days):
    """Списки дат, созданных и закрытых задач за каждый день периода."""
    calendar = [last_day - timedelta(days=shift) for shift in range(days - 1, -1, -1)]
    created = Counter(parse_date(issue["fields"]["created"]).date() for issue in issues)
    closed_dates = (closed_date(issue, closed_statuses) for issue in issues)
    closed = Counter(moment.date() for moment in closed_dates if moment)
    return calendar, [created[day] for day in calendar], [closed[day] for day in calendar]


def top_users(issues, limit):
    """[(имя, задач как исполнитель, задач как репортер)] для самых активных."""
    assignees, reporters = Counter(), Counter()
    for issue in issues:
        for role, counter in (("assignee", assignees), ("reporter", reporters)):
            user = issue["fields"].get(role)
            if user:
                counter[user["displayName"]] += 1
    totals = assignees + reporters
    return [(name, assignees[name], reporters[name])
            for name, _ in totals.most_common(limit)]


def logged_hours(issues, closed_statuses, user=""):
    """Залогированные часы по каждой закрытой задаче."""
    result = []
    for issue in issues:
        if issue["fields"]["status"]["name"] not in closed_statuses:
            continue
        worklogs = (issue["fields"].get("worklog") or {}).get("worklogs", [])
        seconds = sum(entry["timeSpentSeconds"] for entry in worklogs
                      if not user or entry["author"].get("displayName") == user)
        if seconds:
            result.append(seconds / 3600)
    return result


def priority_counts(issues):
    """Количество задач по степени серьёзности."""
    return Counter((issue["fields"].get("priority") or {}).get("name", "Не указан")
                   for issue in issues)
