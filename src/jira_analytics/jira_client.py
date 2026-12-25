"""Получение задач из JIRA REST API."""

import requests

FIELDS = "status,priority,created,resolutiondate,assignee,reporter,worklog"
PAGE_SIZE = 100
TIMEOUT = 60


class JiraError(Exception):
    """Не удалось получить данные из JIRA."""


def get_json(url, params=None):
    """Выполняет GET-запрос и возвращает разобранный JSON."""
    try:
        response = requests.get(url, params=params, timeout=TIMEOUT)
        response.raise_for_status()
        return response.json()
    except (requests.RequestException, ValueError) as error:
        raise JiraError(f"Ошибка запроса к JIRA: {error}") from error


def load_issues(base_url, jql, max_issues):
    """Постранично загружает задачи вместе с историей изменений."""
    issues = []
    total = 0
    while len(issues) < max_issues:
        page = get_json(f"{base_url}/rest/api/2/search", {
            "jql": jql, "fields": FIELDS, "expand": "changelog",
            "startAt": len(issues),
            "maxResults": min(PAGE_SIZE, max_issues - len(issues)),
        })
        total = page["total"]
        for issue in page["issues"]:
            _load_full_worklog(base_url, issue)
        issues += page["issues"]
        print(f"Загружено {len(issues)} из {total}")
        if not page["issues"] or len(issues) >= total:
            break
    if len(issues) < total:
        print(f"ВНИМАНИЕ: взято {len(issues)} из {total}, увеличьте max_issues")
    return issues


def _load_full_worklog(base_url, issue):
    """Поиск отдаёт только первые записи о времени, остальные догружаются."""
    worklog = issue["fields"].get("worklog") or {}
    if worklog.get("total", 0) > len(worklog.get("worklogs", [])):
        url = f"{base_url}/rest/api/2/issue/{issue['key']}/worklog"
        issue["fields"]["worklog"] = get_json(url)
