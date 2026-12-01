"""Импорт формулы и дедлайнов ИИ-агентов без подключения к БД."""

from datetime import date, time
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

from bot.models import Deadline, Subject
from bot.services.deadlines import TBD_DATE
from scripts.import_deadlines import Importer, TAB_DEADLINES, TAB_FORMULAS, fetch_json


def test_import_ai_agents_and_repeat():
    name = 'Разработка ИИ-агентов'
    subject = SimpleNamespace(id=1, name=name, short_name=None, grading_formula=None,
                              grading_weights=None, is_elective=False)
    subject_query = Mock()
    subject_query.all.return_value = [subject]
    saved = {}
    deadline_query = Mock()
    deadline_query.filter_by.side_effect = lambda **key: Mock(
        first=lambda: saved.get((key['subject_id'], key['kind'], key['title'])))
    session = Mock()
    session.query.side_effect = lambda model: subject_query if model is Subject else deadline_query

    def save(row):
        assert isinstance(row, Deadline)
        row.id = len(saved) + 1
        saved[row.subject_id, row.kind, row.title] = row

    session.add.side_effect = save
    source = fetch_json(Path(__file__).resolve().parents[1] / 'scripts/deadlines.json')
    formulas = [row for row in source[TAB_FORMULAS] if row[0] == name]
    deadlines = [row for row in source[TAB_DEADLINES] if row[0] == name]
    importer = Importer(session)
    importer.import_formulas(formulas)
    importer.import_deadlines(deadlines)
    assert importer.stats['created'] == 3
    assert importer.stats['updated'] == 1
    assert not any('WARNING' in line for line in importer.log)
    assert subject.grading_weights == {'project': 0.6, 'exam': 0.4, 'activity': 0.2,
                                       'cap:total': 10, 'optional:exam': 1}
    project = saved[1, 'project', 'Сдача проекта']
    assert (project.due_date, project.due_time) == (date(2026, 12, 25), time(23, 59))
    assert saved[1, 'exam', 'По желанию'].due_date == date(2026, 12, 26)
    activity = saved[1, 'activity', 'Активность на занятиях']
    assert (activity.due_date, activity.due_time, activity.progress_role) == (TBD_DATE, None, 'item')

    repeat = Importer(session)
    repeat.import_formulas(formulas)
    repeat.import_deadlines(deadlines)
    assert repeat.stats['unchanged'] == 4
    assert repeat.stats['created'] == repeat.stats['updated'] == repeat.stats['skipped'] == 0
