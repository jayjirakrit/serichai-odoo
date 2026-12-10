from datetime import datetime, timedelta

from freezegun import freeze_time

from odoo.modules.module import load_script
from odoo.tests import tagged
from odoo.tools import file_path

from .common import WeeklySummaryCase

NOW = '2026-12-09 18:00:00'  # 10/12/2026 01:00 in Bangkok
NOTE = 'ไม่สามารถวิเคราะห์ด้วย AI ได้ในสัปดาห์นี้'
OPEN_LABEL = 'งานที่ยังไม่เสร็จ'
KPI_LABELS = (OPEN_LABEL, 'เกินกำหนด', 'ครบกำหนดใน 7 วัน', 'ความสำคัญสูง')
ATTENTION_TITLE = 'งานที่ต้องติดตาม'
MIGRATION = 'serichai_project_ai/migrations/19.0.1.2.0/post-migration.py'


@freeze_time(NOW)
@tagged('post_install', '-at_install', 'serichai_project_ai')
class TestSummaryEmail(WeeklySummaryCase):
    """Email template and upgrade (test-design 4.1.2)."""

    def _due(self, days):
        """Deadline at 05:00 UTC, `days` after 10/12/2026."""
        return datetime(2026, 12, 10, 5) + timedelta(days=days)

    def _template(self):
        return self.env.ref('serichai_project_ai.mail_template_weekly_summary')

    def _assert_key_numbers(self, tree, numbers):
        for label, number in zip(KPI_LABELS, numbers):
            self.assertEqual(self._block(tree, label), f'{number} {label}')

    def test_tc030_section_order(self):
        """TC-030: header, note, key numbers, stages, attention list and link, in that order."""
        self._task('overdue', date_deadline=self._due(-2))
        self._task('soon', date_deadline=self._due(3))
        self._task('high', priority='1')
        self._task('plain', stage=self.in_progress)
        self._task('done', stage=self.done, state='1_done')
        self._task('cancelled', stage=self.cancelled, state='1_canceled')
        self._task('folded', stage=self.folded_task_stage)
        self._task('archived', active=False)

        mail = self._send()
        tree, text = self._body(mail)

        self.assertEqual(mail.subject, 'สรุปโครงการประจำสัปดาห์: Alpha')
        self._assert_key_numbers(tree, (4, 1, 1, 1))
        (link,) = tree.xpath('//a[@href]')
        position = 0
        for marker in ('Alpha', '10/12/2026', NOTE, *KPI_LABELS, 'To Do', ATTENTION_TITLE, self._squash(link)):
            self.assertIn(marker, text[position:], f"{marker!r} is missing or out of order")
            position = text.index(marker, position) + len(marker)

    def test_tc031_ai_unavailable(self):
        """TC-031: the new note, no status banner, and the overview is still there."""
        self._task('overdue', date_deadline=self._due(-2), priority='1')

        tree, text = self._body(self._send())

        self.assertIn(NOTE, text)
        self.assertNotIn('จึงแสดงเฉพาะรายการงาน', text)
        self.assertNotIn('สถานะโครงการ', text)
        self._assert_key_numbers(tree, (1, 1, 0, 1))
        self.assertEqual(self._stage_rows(tree), [['To Do', '1', '1', '1']])
        self.assertIn(ATTENTION_TITLE, text)
        self.assertIn('เกินกำหนด 2 วัน', self._block(tree, 'overdue'))

    def test_footer_without_task_list_check(self):
        """The footer keeps the AI warning but no longer points to a task list."""
        self._task('open')

        _tree, text = self._body(self._send())

        self.assertNotIn('โปรดตรวจสอบกับรายการงาน', text)
        self.assertIn('การวิเคราะห์ของ AI อาจคลาดเคลื่อน · ไม่รวมรายละเอียดงานและข้อมูลลับ', text)

    def test_tc032_ai_layout_and_no_context(self):
        """TC-032: banner and AI text before the numbers; empty body without the send context."""
        template = self._template()
        payload = {
            'today': '10/12/2026', 'note': None, 'total': 7, 'overdue': 0, 'due_soon': 0, 'high': 0,
            'stages': [], 'attention': [], 'more': 0,
            'ai': {'status': 'at_risk', 'status_label': 'AI-LABEL', 'text': 'AI-TEXT'}}

        body = template.with_context(weekly_summary=payload)._render_field(
            'body_html', self.project.ids)[self.project.id]

        self.assertLess(body.index('AI-LABEL'), body.index('AI-TEXT'))
        self.assertLess(body.index('AI-TEXT'), body.index(OPEN_LABEL))
        self.assertNotIn('ไม่สามารถวิเคราะห์ด้วย AI', body)
        self.assertRegex(str(body), r'>\s*7\s*<')
        empty = template._render_field('body_html', self.project.ids)[self.project.id]
        self.assertFalse(str(empty).strip())

    def test_tc033_stage_table(self):
        """TC-033: one row per stage in order, the no-stage row last, with the three counts."""
        self.todo.sequence = 10
        self.in_progress.sequence = 20
        self._task('wip', stage=self.in_progress, priority='1')
        self._task('late', date_deadline=self._due(-1))
        self._task('fine')
        loose = self._task('loose', stage_id=False)
        self.assertFalse(loose.stage_id, "precondition: the task has no stage")

        tree, _text = self._body(self._send())

        self.assertEqual(self._stage_rows(tree), [
            ['To Do', '2', '1', '0'],
            ['In Progress', '1', '0', '1'],
            ['ไม่มีขั้นตอน', '1', '0', '0'],
        ])

    def test_tc034_attention_lines(self):
        """TC-034: ten blocks with name, stage, date and days overdue, then the remainder line."""
        # 9 older tasks, the 5-day one (10th, still listed) and 4 newer ones (not listed)
        older = {f'older{days:02d}': days for days in range(6, 15)}
        newer = {f'newer{days:02d}': days for days in range(1, 5)}
        for name, days in {**older, **newer, 'five-days': 5}.items():
            self._task(name, date_deadline=self._due(-days))

        tree, text = self._body(self._send())

        listed = {name for name in (*older, *newer, 'five-days') if name in text}
        self.assertEqual(listed, {*older, 'five-days'})
        block = self._block(tree, 'five-days')
        for expected in ('five-days', 'To Do', '05/12/2026', 'เกินกำหนด 5 วัน'):
            self.assertIn(expected, block)
        self.assertIn('และอีก 4 งาน', text)
        self.assertNotIn('อัปเดตล่าสุด', text)

    def test_tc035_nothing_urgent(self):
        """TC-035: the "nothing urgent" line replaces the list."""
        self._task('quiet')
        self._task('far', date_deadline=self._due(20))

        _tree, text = self._body(self._send())

        self.assertIn('ไม่มีงานเร่งด่วน', text)
        self.assertNotIn('และอีก', text)

    def test_tc036_project_link(self):
        """TC-036: one link to the project on the public ERP host, whatever web.base.url says."""
        self.env['ir.config_parameter'].set_param('web.base.url', 'http://localhost:8099')
        self._task('open')

        tree, _text = self._body(self._send())

        self.assertEqual(tree.xpath('//a/@href'), [
            f'https://erp.ch-paisarn.com/mail/view?model=project.project&res_id={self.project.id}'])

    def test_tc037_no_leaks(self):
        """TC-037: no description, confidential text or non-urgent task; names are escaped."""
        self._task('<script>x</script>', date_deadline=self._due(-1),
                   description='DESC-SENTINEL-7731', confidential_description='CONF-SENTINEL-9942')
        self._task('quiet-task', description='DESC-SENTINEL-7731')

        mail = self._send()
        tree, text = self._body(mail)

        body = str(mail.body_html)
        for forbidden in ('DESC-SENTINEL-7731', 'CONF-SENTINEL-9942', 'quiet-task', '<script'):
            self.assertNotIn(forbidden, body)
        self.assertFalse(tree.xpath('//script'))
        self.assertIn('<script>x</script>', text)

    def test_tc038_upgrade_reloads_template(self):
        """TC-038: the migration puts the new body on the same record and keeps project settings."""
        template = self._template()
        template.body_html = '<p>OLD</p>'
        self.env.flush_all()
        recipients = self.project.weekly_summary_user_ids

        load_script(file_path(MIGRATION), 'post_016').migrate(self.env.cr, '19.0.1.0.0')
        self.env.invalidate_all()

        upgraded = self._template()
        self.assertEqual(upgraded.id, template.id)
        self.assertNotIn('OLD', upgraded.body_html)
        self.assertIn(ATTENTION_TITLE, upgraded.body_html)
        self.assertTrue(self.project.weekly_summary_enabled)
        self.assertEqual(self.project.weekly_summary_user_ids, recipients)
