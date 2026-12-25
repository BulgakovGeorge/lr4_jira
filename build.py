"""Сборка дистрибутива dist/jira-analytics.zip."""

import tempfile
import zipapp
import zipfile
from pathlib import Path

ROOT = Path(__file__).parent


def build():
    """Упаковывает код в .pyz и складывает его с настройками и run.bat в ZIP."""
    target = ROOT / "dist" / "jira-analytics.zip"
    target.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as temporary:
        application = Path(temporary) / "jira_analytics.pyz"
        zipapp.create_archive(ROOT / "src", application, main="jira_analytics.main:run",
                              filter=lambda path: "__pycache__" not in path.parts)
        with zipfile.ZipFile(target, "w") as archive:
            archive.write(application, application.name)
            for name in ("config.ini", "requirements.txt", "run.bat", "README.md"):
                archive.write(ROOT / name, name)
    print(f"Создан {target}")


if __name__ == "__main__":
    build()
