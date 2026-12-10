from datetime import date, datetime, timedelta

from freezegun import freeze_time

from odoo import Command
from odoo.tests import tagged

from .common import WeeklySummaryCase

TODAY = date(2026, 12, 10)
NOW = '2026-12-09 18:00:00'  # 10/12/2026 01:00 in Bangkok


@tagged('post_install', '-at_install', 'serichai_project_ai')
class TestSummaryContent(WeeklySummaryCase):
    """Overview rules (test-design 4.1.1)."""

    def _due(self, days):
        """Deadline at 05:00 UTC, `days` after TODAY."""
        return datetime(2026, 12, 10, 5) + timedelta(days=days)

    def _overview(self):
        return self.project.with_context(tz='Asia/Bangkok')._weekly_summary_overview(TODAY)

    def _names(self, overview):
        return [item['name'] for item in overview['attention']]

    def test_tc001_key_numbers(self):
        """TC-001: counts cover open tasks only; priority 1, 2 and 3 are high, 0 is not."""
        self._task('overdue', date_deadline=self._due(-5), priority='0')
        self._task('soon', date_deadline=self._due(2), priority='0')
        for priority in ('1', '2', '3'):
            self._task(f'high{priority}', priority=priority)
        self._task('plain', priority='0')
        # none of these is open, though each would count if it were
        late_and_high = {'date_deadline': self._due(-3), 'priority': '1'}
        self._task('done', stage=self.done, state='1_done', **late_and_high)
        self._task('cancelled', stage=self.cancelled, state='1_canceled', **late_and_high)
        self._task('folded', stage=self.folded_task_stage, **late_and_high)
        self._task('archived', active=False, **late_and_high)

        overview = self._overview()

        self.assertEqual(
            {key: overview[key] for key in ('total', 'overdue', 'due_soon', 'high')},
            {'total': 6, 'overdue': 1, 'due_soon': 1, 'high': 3})

    def test_tc002_date_boundaries(self):
        """TC-002: -5 and -1 are overdue, 0 and +7 due soon, +8 neither."""
        for days in (-5, -1, 0, 7, 8):
            self._task(f'd{days}', date_deadline=self._due(days))

        overview = self._overview()

        self.assertEqual((overview['total'], overview['overdue'], overview['due_soon']), (5, 2, 2))
        self.assertEqual(
            [(i['name'], i['days_overdue']) for i in overview['attention']],
            [('d-5', 5), ('d-1', 1), ('d0', 0), ('d7', 0)])

    def test_tc003_stage_rows(self):
        """TC-003: one row per stage record, in sequence order; empty stages are left out."""
        Stage = self.env['project.task.type']
        link = [Command.link(self.project.id)]
        # created in the reverse of their sequence, so id order differs from stage order
        second = Stage.create({'name': 'Review', 'sequence': 30, 'project_ids': link})
        first = Stage.create({'name': 'Review', 'sequence': 20, 'project_ids': link})
        Stage.create({'name': 'Empty', 'sequence': 10, 'project_ids': link})
        self._task('s1', stage=second, priority='1')
        self._task('f1', stage=first, date_deadline=self._due(-2))
        self._task('f2', stage=first)

        self.assertEqual(self._overview()['stages'], [
            {'name': 'Review', 'total': 2, 'overdue': 1, 'high': 0},
            {'name': 'Review', 'total': 1, 'overdue': 0, 'high': 1},
        ])

    def test_tc004_attention_order(self):
        """TC-004: overdue oldest first, due soon nearest first, other high by date, undated last."""
        self._task('high-undated', priority='1')
        self._task('same-normal', date_deadline=self._due(3), priority='0')
        self._task('od-new', date_deadline=self._due(-2))
        self._task('high-later', date_deadline=self._due(20), priority='1')
        self._task('same-high', date_deadline=self._due(3), priority='1')
        self._task('soon-first', date_deadline=self._due(1))
        self._task('od-old', date_deadline=self._due(-9))

        self.assertEqual(self._names(self._overview()), [
            'od-old', 'od-new', 'soon-first', 'same-high', 'same-normal', 'high-later', 'high-undated'])

    def test_tc005_undated_and_double_match(self):
        """TC-005: undated is never overdue; an overdue high task is listed once and counted twice."""
        self._task('undated-normal')
        self._task('undated-high', priority='1')
        self._task('overdue-high', date_deadline=self._due(-4), priority='1')

        overview = self._overview()

        self.assertEqual(self._names(overview), ['overdue-high', 'undated-high'])
        self.assertEqual(
            (overview['total'], overview['overdue'], overview['due_soon'], overview['high']), (3, 1, 0, 2))
        undated = overview['attention'][1]
        self.assertEqual((undated['deadline'], undated['days_overdue']), (False, 0))

    def test_tc006_attention_cap(self):
        """TC-006: 14 qualifying tasks give the 10 oldest and `more` = 4."""
        for days in range(1, 15):
            self._task(f'late{days:02d}', date_deadline=self._due(-days))

        overview = self._overview()

        self.assertEqual(self._names(overview), [f'late{days:02d}' for days in range(14, 4, -1)])
        self.assertEqual((overview['more'], overview['overdue']), (4, 14))

    def test_tc007_nothing_urgent(self):
        """TC-007: no urgent task gives an empty list while counts and stages stay filled."""
        self._task('undated')
        self._task('far', date_deadline=self._due(8))

        overview = self._overview()

        self.assertEqual((overview['attention'], overview['more']), ([], 0))
        self.assertEqual(
            (overview['total'], overview['overdue'], overview['due_soon'], overview['high']), (2, 0, 0, 0))
        self.assertEqual(overview['stages'], [{'name': 'To Do', 'total': 2, 'overdue': 0, 'high': 0}])

    def test_tc008_no_stage(self):
        """TC-008: a task without stage is counted in the last row and labelled on its line."""
        loose = self._task('loose', stage_id=False, date_deadline=self._due(-1))
        self.assertFalse(loose.stage_id, "precondition: the task has no stage")
        self._task('staged')

        overview = self._overview()

        self.assertEqual(overview['stages'], [
            {'name': 'To Do', 'total': 1, 'overdue': 0, 'high': 0},
            {'name': 'ไม่มีขั้นตอน', 'total': 1, 'overdue': 1, 'high': 0},
        ])
        self.assertEqual(
            [(i['name'], i['stage']) for i in overview['attention']], [('loose', 'ไม่มีขั้นตอน')])

    @freeze_time(NOW)
    def test_tc009_bangkok_date(self):
        """TC-009: the sender dates everything in Bangkok even when the env has no timezone."""
        self.env.user.tz = False
        self._task('late-evening', date_deadline=datetime(2026, 12, 9, 17, 30))  # 10/12 in Bangkok
        self._task('early-evening', date_deadline=datetime(2026, 12, 9, 16, 30))  # 09/12 in Bangkok

        tree, text = self._body(self._send(self.project.with_context(tz=False)))

        self.assertIn('จัดทำเมื่อ: 10/12/2026', text)
        self.assertEqual(self._block(tree, 'เกินกำหนด'), '1 เกินกำหนด')
        self.assertEqual(self._block(tree, 'ครบกำหนดใน 7 วัน'), '1 ครบกำหนดใน 7 วัน')
        self.assertIn('เกินกำหนด 1 วัน', self._block(tree, 'early-evening'))
        self.assertNotIn('เกินกำหนด', self._block(tree, 'late-evening'))

    def test_tc010_more_than_200_tasks(self):
        """TC-010: the overview covers all open tasks; the AI tool keeps its 200 cap."""
        self.env['project.task'].create([{
            'name': f't{i:03d}',
            'project_id': self.project.id,
            'stage_id': (self.todo if i % 2 else self.in_progress).id,
            'date_deadline': self._due(-1 - i % 30),
        } for i in range(205)])

        overview = self._overview()

        self.assertEqual((overview['total'], overview['overdue'], overview['more']), (205, 205, 195))
        self.assertEqual(len(overview['attention']), 10)
        self.assertEqual(sum(row['total'] for row in overview['stages']), 205)
        self.assertEqual(sum(row['overdue'] for row in overview['stages']), 205)
        tool = self.project._ai_get_task_summary()
        self.assertEqual((len(tool['tasks']), tool['total']), (200, 205))
