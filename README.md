# Аналитика задач JIRA

Нужен Python 3.10+ (при установке отметьте «Add python.exe to PATH»).

Запуск: распакуйте архив и запустите `run.bat`. Настройки в `config.ini`,
графики появятся в папке `reports`.

Разработка: `pip install -r requirements.txt pytest`, тесты `python -m pytest`,
сборка `python build.py`.

Модули: `jira_client` (REST API), `metrics` (расчёты), `charts` (графики), `main` (запуск).

Выборка: задачи, созданные или решённые за `days` дней. «Закрыта» означает статус
из `closed_statuses`. Даты считаются в UTC.
