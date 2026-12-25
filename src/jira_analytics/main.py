"""Запуск: чтение настроек, загрузка задач, построение графиков."""

import configparser
import sys
from datetime import datetime, timezone
from pathlib import Path

from . import charts, metrics
from .jira_client import JiraError, load_issues


def build_reports(config_path):
    """Строит все графики по настройкам из файла."""
    config = configparser.ConfigParser()
    with open(config_path, encoding="utf-8") as file:
        config.read_file(file)
    jira, report = config["jira"], config["report"]
    days = jira.getint("days")
    statuses = {name.strip() for name in report["closed_statuses"].split(",")}
    jql = (f"project = {jira['project']} AND "
           f"(created >= -{days}d OR resolutiondate >= -{days}d)")
    print(f"JQL: {jql}")
    issues = load_issues(jira["url"].rstrip("/"), jql, jira.getint("max_issues"))

    output = Path(config_path).parent / report["output"]
    output.mkdir(parents=True, exist_ok=True)
    charts.histogram(metrics.open_days(issues, statuses),
                     "Время в открытом состоянии", "дни", output / "1_open_time.png")
    charts.status_histograms(metrics.status_days(issues, statuses), output)
    today = datetime.now(timezone.utc).date()
    charts.flow_chart(*metrics.daily_flow(issues, statuses, today, days),
                      output / "3_daily_flow.png")
    charts.users_chart(metrics.top_users(issues, report.getint("top_users")),
                       output / "4_top_users.png")
    hours = metrics.logged_hours(issues, statuses, report.get("worklog_user", ""))
    charts.histogram(hours, "Залогированное время", "часы", output / "5_logged_time.png")
    charts.priority_chart(metrics.priority_counts(issues), output / "6_priority.png")
    print(f"Графики сохранены в {output}")


def run():
    """Точка входа; путь к настройкам можно передать аргументом."""
    config_path = sys.argv[1] if len(sys.argv) > 1 else "config.ini"
    try:
        build_reports(config_path)
    except JiraError as error:
        sys.exit(str(error))
    except (OSError, KeyError, ValueError, configparser.Error) as error:
        sys.exit(f"Ошибка настроек или данных: {error!r}")


if __name__ == "__main__":
    run()
