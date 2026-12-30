#!/usr/bin/env python3
"""
Ежедневная проверка расписания в Google Sheet на изменения.

Скачивает таблицу (xlsx-экспорт, доступ «по ссылке»), сравнивает с прошлым
снимком (data/schedule_watch/snapshot.json) и, если что-то поменялось:
  - пишет задание разработчику: docs/schedule_update_<дата>_developer.md
  - показывает уведомление macOS (и печатает итог в stdout / лог)
  - обновляет снимок

Первый запуск только сохраняет исходный снимок.
Ничего не пишет в БД и не трогает бота — обновление готовит разработчик.

    python3 scripts/check_schedule_changes.py                 # обычный запуск
    python3 scripts/check_schedule_changes.py --source f.xlsx # взять локальный файл (тест)
    python3 scripts/check_schedule_changes.py --dry-run       # ничего не писать

Зависимость: openpyxl (pip3 install openpyxl).
"""
import argparse
import io
import json
import re
import subprocess
import sys
import urllib.request
from datetime import datetime
from pathlib import Path

import openpyxl

SHEET_ID = "18efQYIdXORJzT4Z7G0IfTTcrkAoZxTEPtAVXXXjNKSg"
EXPORT_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=xlsx"
SHEET_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/edit"

ROOT = Path(__file__).resolve().parent.parent
WATCH_DIR = ROOT / "data" / "schedule_watch"
SNAPSHOT = WATCH_DIR / "snapshot.json"
DOCS_DIR = ROOT / "docs"
MAX_CHANGES_IN_NOTE = 400


def norm(value):
    if value is None:
        return ""
    return re.sub(r"\s+", " ", str(value)).strip()


def download(url):
    req = urllib.request.Request(url, headers={"User-Agent": "mnad-schedule-watch/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = resp.read()
    if not data.startswith(b"PK"):
        raise RuntimeError(
            "Вместо xlsx пришёл не файл (скорее всего, таблица закрыта для доступа по ссылке)"
        )
    return data


def take_snapshot(xlsx_bytes):
    """{лист: {ячейка: 'текст' или 'текст ⇒ https://ссылка'}} только по непустым ячейкам."""
    wb = openpyxl.load_workbook(io.BytesIO(xlsx_bytes), data_only=True)
    snap = {}
    for ws in wb.worksheets:
        cells = {}
        for row in ws.iter_rows():
            for c in row:
                text = norm(c.value)
                link = c.hyperlink.target if c.hyperlink and c.hyperlink.target else ""
                if not text and not link:
                    continue
                cells[c.coordinate] = f"{text} ⇒ {link}" if link else text
        snap[ws.title] = cells
    return snap


def diff(old, new):
    changes = {"sheets_added": [], "sheets_removed": [], "added": [], "removed": [], "changed": []}
    changes["sheets_added"] = [s for s in new if s not in old]
    changes["sheets_removed"] = [s for s in old if s not in new]
    for sheet in new:
        if sheet not in old:
            continue
        o, n = old[sheet], new[sheet]
        for cell, val in n.items():
            if cell not in o:
                changes["added"].append((sheet, cell, val))
            elif o[cell] != val:
                changes["changed"].append((sheet, cell, o[cell], val))
        for cell, val in o.items():
            if cell not in n:
                changes["removed"].append((sheet, cell, val))
    return changes


def total(changes):
    return sum(len(v) for v in changes.values())


def render_note(changes, today):
    lines = [
        f"# Обновление расписания {today} — промт для разработчика",
        "",
        "## Контекст",
        "",
        f"Ежедневная проверка нашла изменения в [таблице расписания]({SHEET_URL}). "
        "Нужно подготовить обновление: проверить, что именно поменялось, "
        "обновить `scripts/schedule_parsed.jsonl` / `schedule_5module_parsed.jsonl` "
        "(или запустить парсер), прогнать `python -m scripts.import_schedule <файл> --dry-run`, "
        "затем импорт и деплой по `scripts/deploy.sh`. Импорт ничего не удаляет из БД — "
        "отменённые и перенесённые занятия нужно убрать вручную.",
        "",
        f"Всего изменений: **{total(changes)}**.",
        "",
    ]
    if changes["sheets_added"]:
        lines += ["## Новые листы", ""] + [f"- {s}" for s in changes["sheets_added"]] + [""]
    if changes["sheets_removed"]:
        lines += ["## Удалённые листы", ""] + [f"- {s}" for s in changes["sheets_removed"]] + [""]

    budget = MAX_CHANGES_IN_NOTE

    def section(title, items, fmt):
        nonlocal budget
        if not items:
            return []
        out = [f"## {title} ({len(items)})", ""]
        shown = max(budget, 0)
        for it in items[:shown]:
            out.append(fmt(it))
        if len(items) > shown:
            out.append(f"- … и ещё {len(items) - shown} (полный список — сравнить с таблицей)")
        budget -= len(items)
        return out + [""]

    lines += section("Изменено", changes["changed"],
                     lambda x: f"- `{x[0]}!{x[1]}`: «{x[2]}» → «{x[3]}»")
    lines += section("Добавлено", changes["added"],
                     lambda x: f"- `{x[0]}!{x[1]}`: «{x[2]}»")
    lines += section("Удалено", changes["removed"],
                     lambda x: f"- `{x[0]}!{x[1]}`: было «{x[2]}»")
    return "\n".join(lines).rstrip() + "\n"


def notify(title, message):
    print(f"{title}: {message}")
    if sys.platform == "darwin":
        safe = lambda s: s.replace("\\", "\\\\").replace('"', '\\"')
        subprocess.run(
            ["osascript", "-e",
             f'display notification "{safe(message)}" with title "{safe(title)}" sound name "Glass"'],
            check=False,
        )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", help="локальный xlsx вместо скачивания (для теста)")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    try:
        data = Path(args.source).read_bytes() if args.source else download(EXPORT_URL)
        new = take_snapshot(data)
    except Exception as e:  # сеть, закрытый доступ, битый файл
        notify("Расписание МНАД: ошибка проверки", str(e)[:180])
        return 1

    if not SNAPSHOT.exists():
        if not args.dry_run:
            WATCH_DIR.mkdir(parents=True, exist_ok=True)
            SNAPSHOT.write_text(json.dumps(new, ensure_ascii=False, indent=1), encoding="utf-8")
        notify("Расписание МНАД",
               f"Исходный снимок сохранён (ячеек: {sum(len(v) for v in new.values())}, листов: {len(new)})")
        return 0

    old = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    changes = diff(old, new)
    n = total(changes)
    if n == 0:
        print("Изменений нет")
        return 0

    today = datetime.now().strftime("%Y-%m-%d")
    if args.dry_run:
        print(render_note(changes, today))
        return 0

    note_path = DOCS_DIR / f"schedule_update_{today}_developer.md"
    if note_path.exists():  # второе изменение за день — не затираем первое
        note_path = DOCS_DIR / f"schedule_update_{today}_{datetime.now():%H%M}_developer.md"
    note_path.write_text(render_note(changes, today), encoding="utf-8")
    SNAPSHOT.write_text(json.dumps(new, ensure_ascii=False, indent=1), encoding="utf-8")
    notify("Расписание МНАД изменилось",
           f"{n} изм. Задание разработчику: docs/{note_path.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
