"""
Дедлайны: выборки из БД и тексты экранов (Telegram HTML).

Макеты — docs/ui_deadlines.md. Всё, что зависит от «сегодня», принимает now/today
параметром, чтобы экраны и рассылку можно было проверить на любой дате.
"""
from collections import defaultdict
from datetime import date, datetime, time, timedelta
from html import escape

import pytz

from bot.models import Deadline, LessonType, Module, Schedule, Subject, User, UserProgress

MOSCOW_TZ = pytz.timezone('Europe/Moscow')
END_OF_DAY = time(23, 59)
# «Дата уточняется»: срок пока известен только текстом (deadlines.note). В БД дата обязательна,
# поэтому ставим заведомо далёкую — в рассылки, график и «❗» такая строка не попадает.
TBD_DATE = date(2099, 12, 31)
TBD_TEXT = "дата уточняется"
URGENT_DAYS = 2          # «❗», если осталось меньше 2 дней (сегодня или завтра)
DIGEST_OFFSETS = (0, 1, 2, 4)   # 0 — в сам день срока
BLOCK_MAX_LINES = 4
NAME_LIMIT = 25
NO_INFO = "<i>нет информации</i>"
WEEKDAYS = ['пн', 'вт', 'ср', 'чт', 'пт', 'сб', 'вс']
NOT_A_SUBJECT = ('Встреча',)  # типы занятий, которые не делают запись предметом

KIND_BLOCKS = (          # порядок блоков в карточке
    ('hw', '📝', 'ДЗ'),
    ('quiz', '🧠', 'Квизы/КР'),   # в таблице курса квизы и КР в одной колонке
    ('test', '📋', 'КР'),
    ('project', '🛠', 'Проект'),
    ('exam', '🎓', 'Экзамен'),
    ('milestone', '📌', 'Этапы'),  # ВКР и прочие этапы без ДЗ/экзамена
)
KIND_IN_DIGEST = {'hw': 'ДЗ', 'quiz': 'квиз/КР', 'test': 'КР', 'exam': 'экзамен', 'milestone': '',
                  'project': 'проект'}
OPTIONAL_KINDS = {'test', 'milestone', 'project'}  # блок показываем, только если в нём что-то есть
HARD_SUFFIX = " жёсткий"  # «№1 жёсткий (…)» — штрафной срок к «№1» того же предмета и типа


def now_msk() -> datetime:
    """Текущее время МСК без tzinfo — в БД даты и время хранятся «наивными»."""
    return datetime.now(MOSCOW_TZ).replace(tzinfo=None)


# ---------------------------------------------------------------------------
# Свойства одного дедлайна
# ---------------------------------------------------------------------------

def is_tbd(d) -> bool:
    return d.due_date >= TBD_DATE


def tbd_text(d) -> str:
    return (getattr(d, 'note', None) or TBD_TEXT).strip()


def due_at(d: Deadline) -> datetime:
    return datetime.combine(d.due_date, d.due_time or END_OF_DAY)


def is_past(d: Deadline, now: datetime) -> bool:
    return due_at(d) < now


def days_left(d: Deadline, today: date) -> int:
    return (d.due_date - today).days


def is_urgent(d: Deadline, now: datetime) -> bool:
    return not is_past(d, now) and days_left(d, now.date()) < URGENT_DAYS


def display_name(subject: Subject) -> str:
    """Имя для кнопок и утреннего сообщения: short_name, полное или обрезка по слову."""
    if subject.short_name:
        return subject.short_name.strip()
    name = subject.name.strip()
    if len(name) <= NAME_LIMIT:
        return name
    cut = name[:NAME_LIMIT - 1]
    if name[NAME_LIMIT - 1] != ' ' and ' ' in cut:
        cut = cut[:cut.rfind(' ')]
    return cut.rstrip(' ,.:;—-') + '…'


# ---------------------------------------------------------------------------
# Выборки
# ---------------------------------------------------------------------------

def get_current_module(db, today: date):
    """Перенесено в bot/services/modules.py (там же каникулы между модулями)."""
    from bot.services.modules import get_current_module as current
    return current(db, today)


def get_module_subjects(db, module: Module) -> list:
    """Предметы модуля: DISTINCT subject из schedule в пределах дат модуля (без встреч)."""
    subject_ids = (db.query(Schedule.subject_id)
                   .join(LessonType, Schedule.lesson_type_id == LessonType.id)
                   .filter(Schedule.lesson_date.between(module.start_date, module.end_date),
                           LessonType.name.notin_(NOT_A_SUBJECT))
                   .distinct())
    return db.query(Subject).filter(Subject.id.in_(subject_ids)).all()


def get_screen_subjects(db, module, today: date) -> list:
    """Предметы модуля module (обычно смотримого — modules.get_view_module):
    занятия и дедлайны в его датах; у текущего модуля — ещё всё с будущими дедлайнами (ВКР и т.п.).
    module=None (модулей нет) — только предметы с будущими дедлайнами."""
    from bot.services.modules import get_current_module as current_module, module_subject_ids
    current = current_module(db, today)
    is_current = module is None or current is None or module.id == current.id
    lesson_ids = [s.id for s in get_module_subjects(db, module)] if module else []
    deadlines = db.query(Deadline.subject_id, Deadline.due_date).filter(Deadline.kind != 'activity').all()
    ids = module_subject_ids(module, today, is_current, lesson_ids, deadlines)
    return db.query(Subject).filter(Subject.id.in_(ids)).all() if ids else []


def get_subject_deadlines(db, subject_ids) -> dict:
    """{subject_id: [Deadline, ...]} отсортировано по сроку."""
    result = defaultdict(list)
    if not subject_ids:
        return result
    rows = (db.query(Deadline)
            .filter(Deadline.subject_id.in_(list(subject_ids)))
            .all())
    for d in sorted(rows, key=due_at):
        result[d.subject_id].append(d)
    return result


# ---------------------------------------------------------------------------
# Экран «⏳ Дедлайны»: список предметов
# ---------------------------------------------------------------------------

def build_subject_buttons(subjects, deadlines_by_subject: dict, now: datetime,
                          mark_urgent: bool = True, done: list = (), by_name: bool = False) -> list:
    """
    [(subject_id, текст_кнопки), ...] в порядке: срочные, дальше по ближайшему
    дедлайну, предметы без будущих дедлайнов — в конце. ВКР (только этапы) всегда
    последняя: «❗» получает, но место не меняет. mark_urgent=False — тот же порядок
    без «❗» («Мой прогресс»). done — сданное студентом: не делает предмет срочным
    и не участвует в сортировке. by_name=True — нетекущий модуль: без «❗», по названию
    (сначала кириллица, потом латиница), ВКР последней.
    """
    if by_name:
        from bot.services.modules import name_key
        items = []
        for s in subjects:
            own = deadlines_by_subject.get(s.id, [])
            pinned_last = bool(own) and all(d.kind == 'milestone' for d in own)
            items.append((pinned_last, name_key(display_name(s)), s.id, display_name(s)))
        items.sort()
        return [(sid, name) for *_, sid, name in items]
    items = []
    for s in subjects:
        own = deadlines_by_subject.get(s.id, [])
        pinned_last = bool(own) and all(d.kind == 'milestone' for d in own)
        upcoming = [d for d in without_done(own, done) if d.kind != 'activity' and not is_past(d, now)]
        nearest = min((due_at(d) for d in upcoming), default=None)
        urgent = any(is_urgent(d, now) for d in upcoming)
        items.append((pinned_last, not urgent, nearest is None, nearest or datetime.max,
                      display_name(s), s.id, urgent))
    items.sort()
    return [(sid, f"❗ {name}" if urgent and mark_urgent else name) for *_, name, sid, urgent in items]


def render_deadlines_screen(has_subjects: bool, is_current: bool = True) -> str:
    """В нетекущем модуле подсказка без «❗» — срочное показывается только в текущем."""
    if not has_subjects:
        hint = NO_INFO
    else:
        hint = "Выберите предмет · ❗ — меньше 2 дней" if is_current else "Выберите предмет"
    return f"⏳ <b>Дедлайны</b>\n{hint}"


# ---------------------------------------------------------------------------
# Карточка предмета
# ---------------------------------------------------------------------------

def format_due(d: Deadline) -> str:
    """«05.10» или «05.10, 18:00»; срок текстом — «дата уточняется»."""
    if is_tbd(d):
        return TBD_TEXT
    s = d.due_date.strftime('%d.%m')
    if d.due_time and d.due_time != END_OF_DAY:
        s += f", {d.due_time.strftime('%H:%M')}"
    return s


def format_deadline_line(d: Deadline, now: datetime, marked: set = frozenset(),
                         closed: set = frozenset()) -> str:
    """marked — id, которые студент отметил сданными («✅» + зачёркнуто);
    closed — они же плюс их пары «жёсткий» (просто зачёркнуто, без «❗» и «осталось»)."""
    if is_tbd(d):   # срок пока текстом: «№1 · <i>мягкий — выкладка ДЗ №2 + 1 неделя …</i>»
        base = f"{escape(d.title)} · <i>{escape(tbd_text(d))}</i>"
        return f"✅ <s>{base}</s>" if d.id in marked else base
    parts = [escape(d.title), f"<b>{format_due(d)}</b>"]
    if d.kind == 'milestone':
        parts.reverse()  # у этапов ВКР длинные названия — дата впереди
    base = " · ".join(filter(None, parts))
    if d.id in marked:
        return f"✅ <s>{base}</s>"
    if d.id in closed or is_past(d, now):
        return f"<s>{base}</s>"
    left = days_left(d, now.date())
    remain = "сегодня" if left == 0 else f"осталось {left} дн"
    line = f"{base} · <i>{remain}</i>"
    return f"❗ {line}" if left < URGENT_DAYS else line


def _render_block(deadlines: list, now: datetime, marked: set = frozenset(),
                  closed: set = frozenset()) -> list:
    if not deadlines:
        return [NO_INFO]
    # «Закрытые» — прошедшие и сданные; лишние строки прячем, начиная с самых старых закрытых
    finished = [d for d in deadlines if d.id in closed or is_past(d, now)]  # список отсортирован по сроку
    hidden = max(0, min(len(finished), len(deadlines) - BLOCK_MAX_LINES))
    hidden_ids = {id(d) for d in finished[:hidden]}
    lines = [format_deadline_line(d, now, marked, closed) for d in deadlines if id(d) not in hidden_ids]
    if hidden:
        lines.append(f"<i>ещё {hidden} закрытых</i>")
    return lines


def render_subject_card(subject: Subject, deadlines: list, now: datetime, done: list = ()) -> str:
    """done — дедлайны, которые студент отметил сданными в «📈 Мой прогресс»."""
    deadlines = [d for d in deadlines if d.kind != 'activity']
    marked = {d.id for d in done}
    closed = done_ids(deadlines, done)
    title = f"<b>{escape(subject.name)}</b>"
    if not deadlines:  # все блоки пусты — одна строка (+ формула, если есть)
        parts = [title, NO_INFO]
        if subject.grading_formula:
            parts.append(_render_formula(subject))
        return "\n\n".join(parts)

    by_kind = defaultdict(list)
    for d in sorted(deadlines, key=due_at):
        by_kind[d.kind].append(d)

    only_milestones = bool(deadlines) and set(by_kind) == {'milestone'}
    parts = [title]
    for kind, icon, label in KIND_BLOCKS:
        if kind in OPTIONAL_KINDS and not by_kind[kind]:
            continue
        if only_milestones and kind != 'milestone':
            continue  # у ВКР нет ДЗ/квизов/экзамена — пустые блоки не нужны
        parts.append("\n".join([f"{icon} <b>{label}</b>", *_render_block(by_kind[kind], now, marked, closed)]))

    if subject.grading_formula or not only_milestones:
        parts.append(_render_formula(subject))
    return "\n\n".join(parts)


def _render_formula(subject: Subject) -> str:
    formula = (f"<code>Итог = {escape(subject.grading_formula.strip())}</code>"
               if subject.grading_formula else NO_INFO)
    return f"🧮 <b>Формула</b>\n{formula}"


def _digest_title(d: Deadline) -> str:
    """Этап ВКР в рассылке — со строчной буквы («ВКР — выбор …»), аббревиатуры не трогаем."""
    title = d.title.strip()
    first_word = title.split(' ', 1)[0]
    if d.kind == 'milestone' and title and not first_word.isupper():
        title = title[0].lower() + title[1:]
    return title


# ---------------------------------------------------------------------------
# Утреннее сообщение (в день срока и за 1, 2, 4 дня)
# ---------------------------------------------------------------------------

def get_digest_deadlines(db, today: date, offsets=DIGEST_OFFSETS) -> list:
    dates = [today + timedelta(days=n) for n in offsets]
    return db.query(Deadline).filter(Deadline.due_date.in_(dates), Deadline.kind != 'activity').all()


def hard_base_key(d: Deadline):
    """(subject_id, kind, «№1») для штрафного срока «№1 жёсткий (…)», иначе None."""
    if HARD_SUFFIX not in d.title:
        return None
    return d.subject_id, d.kind, d.title.split(HARD_SUFFIX, 1)[0].strip()


def done_ids(deadlines: list, done) -> set:
    """id сданных студентом (done) среди deadlines плюс жёстких сроков к ним («№1» → «№1 жёсткий …»)."""
    marked = {d.id for d in done}
    keys = {(d.subject_id, d.kind, d.title) for d in done}
    return {d.id for d in deadlines if d.id in marked or hard_base_key(d) in keys}


def without_done(deadlines: list, done) -> list:
    """Дедлайны без сданных студентом (done) и без жёстких сроков к сданным заданиям."""
    closed = done_ids(deadlines, done)
    return [d for d in deadlines if d.id not in closed]


def get_done_by_user(db, user_ids) -> dict:
    """{user_id: [Deadline, …]} — что студенты отметили сданным в «📈 Мой прогресс»."""
    result = defaultdict(list)
    if not user_ids:
        return result
    rows = (db.query(UserProgress.user_id, Deadline)
            .join(Deadline, UserProgress.deadline_id == Deadline.id)
            .filter(UserProgress.done_at.isnot(None), UserProgress.user_id.in_(list(user_ids))))
    for user_id, d in rows:
        result[user_id].append(d)
    return result


def get_done_deadlines(db, user_id) -> list:
    """Сданное одним студентом; user_id=None (не авторизован / не найден) — пусто."""
    return get_done_by_user(db, [user_id] if user_id else []).get(user_id, [])


def get_done_for_telegram_id(db, telegram_id) -> list:
    user = db.query(User).filter(User.telegram_id == str(telegram_id)).first()
    return get_done_deadlines(db, user.id if user else None)


def render_deadline_digest(deadlines: list, today: date, offsets=DIGEST_OFFSETS):
    """Текст сообщения или None, если в этот день напоминать не о чем."""
    groups = defaultdict(list)
    for d in deadlines:
        if d.kind == 'activity':
            continue
        n = days_left(d, today)
        if n in offsets:
            groups[n].append(d)
    if not groups:
        return None

    titles = {0: "🔥 <b>Сегодня</b>", 1: "❗ <b>Завтра</b>", 2: "<b>Через 2 дня</b>", 4: "<b>Через 4 дня</b>"}
    parts = ["⏳ <b>Дедлайны</b>"]
    for n in offsets:
        if not groups[n]:
            continue
        day = today + timedelta(days=n)
        lines = [f"{titles[n]} · {WEEKDAYS[day.weekday()]} {day.strftime('%d.%m')}"]
        for d in sorted(groups[n], key=lambda x: (display_name(x.subject), due_at(x))):
            what = " ".join(filter(None, [KIND_IN_DIGEST[d.kind], escape(_digest_title(d))]))
            until = f" · до {d.due_time:%H:%M}" if n == 0 and d.due_time else ""
            lines.append(f"{escape(display_name(d.subject))} — {what}{until}")
        parts.append("\n".join(lines))
    return "\n\n".join(parts)
