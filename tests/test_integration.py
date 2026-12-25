import pytest
from sample import issue

from jira_analytics import jira_client, main

CONFIG = """[jira]
url = http://jira.test
project = DEMO
days = 400
max_issues = 100
[report]
closed_statuses = Closed
top_users = 30
output = reports
"""


class Response:
    """Ответ сервера, подменяющий настоящий HTTP-запрос."""

    def raise_for_status(self):
        pass

    def json(self):
        return {"total": 1, "issues": [issue([(3, "Open", "Closed")])]}


def test_full_run_creates_six_kinds_of_charts(tmp_path, monkeypatch):
    monkeypatch.setattr(jira_client.requests, "get", lambda *args, **kwargs: Response())
    config = tmp_path / "config.ini"
    config.write_text(CONFIG, encoding="utf-8")
    main.build_reports(config)
    assert {path.name[0] for path in (tmp_path / "reports").glob("*.png")} == set("123456")


def test_connection_error_is_reported(monkeypatch):
    def fail(*args, **kwargs):
        raise jira_client.requests.ConnectionError("нет сети")

    monkeypatch.setattr(jira_client.requests, "get", fail)
    with pytest.raises(jira_client.JiraError):
        jira_client.load_issues("http://jira.test", "project = DEMO", 10)
