"""Построение графиков и сохранение их в PNG."""

import re
from itertools import accumulate

import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt  # noqa: E402

PRIORITIES = ["Blocker", "Critical", "Major", "Minor", "Trivial"]


def _save(path, title, xlabel, ylabel):
    plt.title(title)
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.tight_layout()
    plt.savefig(path, dpi=130)
    plt.close()


def histogram(values, title, unit, path):
    """Гистограмма: сколько задач приходится на каждый интервал времени."""
    plt.figure(figsize=(10, 5))
    if values:
        plt.hist(values, bins=30, edgecolor="black")
    _save(path, f"{title} (задач: {len(values)})", f"Время, {unit}", "Количество задач")


def status_histograms(durations, directory):
    """Отдельная гистограмма для каждого статуса."""
    for status, values in durations.items():
        name = re.sub(r"\W+", "_", status)
        histogram(values, f"Время в статусе «{status}»", "дни",
                  directory / f"2_status_{name}.png")


def flow_chart(days, created, closed, path):
    """Созданные и закрытые задачи по дням и накопительные итоги."""
    figure, (top, bottom) = plt.subplots(2, 1, figsize=(12, 8), sharex=True)
    top.plot(days, created, label="Создано")
    top.plot(days, closed, label="Закрыто")
    top.set_title("Задачи по дням")
    top.set_ylabel("Задач в день")
    top.legend()
    bottom.plot(days, list(accumulate(created)), label="Создано, всего")
    bottom.plot(days, list(accumulate(closed)), label="Закрыто, всего")
    bottom.legend()
    figure.autofmt_xdate()
    _save(path, "Накопительный итог", "Дата", "Количество задач")


def users_chart(rows, path):
    """Топ пользователей по числу задач."""
    plt.figure(figsize=(11, 9))
    names = [name for name, _, _ in rows]
    assigned = [count for _, count, _ in rows]
    reported = [count for _, _, count in rows]
    plt.barh(names, assigned, label="Исполнитель")
    plt.barh(names, reported, left=assigned, label="Репортер")
    plt.gca().invert_yaxis()
    if rows:
        plt.legend()
    _save(path, "Топ пользователей", "Количество задач", "Пользователь")


def priority_chart(counts, path):
    """Количество задач по приоритетам, от самых серьёзных."""
    names = sorted(counts, key=lambda name: PRIORITIES.index(name)
                   if name in PRIORITIES else len(PRIORITIES))
    plt.figure(figsize=(9, 5))
    plt.bar(names, [counts[name] for name in names])
    _save(path, "Задачи по степени серьёзности", "Приоритет", "Количество задач")
