@echo off
cd /d "%~dp0"
python -m pip install -r requirements.txt
if errorlevel 1 goto end
if exist jira_analytics.pyz (
  python jira_analytics.pyz config.ini
) else (
  set PYTHONPATH=src
  python -m jira_analytics.main config.ini
)
:end
pause
