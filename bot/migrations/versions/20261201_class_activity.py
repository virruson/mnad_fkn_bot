"""Отдельная оценка активности на занятиях в «Моем прогрессе»."""

from alembic import op

revision = '20261201_class_activity'
down_revision = '20261011_deadline_note'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.drop_constraint('ck_deadlines_kind', 'deadlines', type_='check')
    op.create_check_constraint('ck_deadlines_kind', 'deadlines',
                               "kind IN ('hw', 'quiz', 'test', 'exam', 'milestone', 'project', 'activity')")


def downgrade() -> None:
    # Не удаляем оценки студентов: откат ограничения возможен только без строк activity.
    op.drop_constraint('ck_deadlines_kind', 'deadlines', type_='check')
    op.create_check_constraint('ck_deadlines_kind', 'deadlines',
                               "kind IN ('hw', 'quiz', 'test', 'exam', 'milestone', 'project')")
