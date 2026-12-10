import json
from unittest.mock import patch

from lxml import html

from odoo import Command
from odoo.tests import new_test_user

from odoo.addons.serichai_ai_connector.tests.common import AiConnectorCase

CONNECTION_PARAM = 'serichai_project_ai.ai_connection_id'


class WeeklySummaryCase(AiConnectorCase):
    """Shared fixtures (test-design section 6). No test methods."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        env = cls.env
        cls.user_pm = new_test_user(env, login='ws_pm', groups='base.group_user,project.group_project_manager')
        cls.exec_a = new_test_user(env, login='ws_exec_a', email='a@example.com', groups='base.group_user')
        cls.exec_b = new_test_user(env, login='ws_exec_b', email='b@example.com', groups='base.group_user')
        cls.exec_archived = new_test_user(
            env, login='ws_exec_arch', email='arch@example.com', groups='base.group_user')
        cls.exec_archived.active = False
        cls.exec_unlisted = new_test_user(env, login='ws_exec_unl', email='u@example.com', groups='base.group_user')
        cls.user_portal = new_test_user(env, login='ws_portal', email='p@example.com', groups='base.group_portal')
        cls.recipients = cls.exec_a | cls.exec_b

        Stage = env['project.project.stage']
        cls.project_stage_open = Stage.create({'name': 'WS Open'})
        cls.project_stage_folded = Stage.create({'name': 'WS Folded', 'fold': True})
        cls.project = env['project.project'].create({
            'name': 'Alpha',
            'stage_id': cls.project_stage_open.id,
            'weekly_summary_enabled': True,
            'weekly_summary_user_ids': [Command.set(cls.recipients.ids)],
            'task_properties_definition': [
                {'name': 'value', 'type': 'integer', 'string': 'Project Value'}],
        })
        TaskStage = env['project.task.type']
        cls.todo, cls.in_progress, cls.done, cls.cancelled = [
            TaskStage.create({'name': name, 'project_ids': [Command.link(cls.project.id)], 'fold': fold})
            for name, fold in (('To Do', False), ('In Progress', False), ("Done", False), ("Cancelled", False))]
        cls.folded_task_stage = TaskStage.create({
            'name': 'Folded', 'project_ids': [Command.link(cls.project.id)], 'fold': True})
        env['ir.config_parameter'].set_param(CONNECTION_PARAM, cls.connection_openai.id)

    @classmethod
    def _task(cls, name, project=None, stage=None, **vals):
        """Create a task. A `state` of 1_done/1_canceled marks it closed.
        `confidential_description` is written only when that field exists."""
        vals.setdefault('stage_id', (stage or cls.todo).id)
        if 'confidential_description' in vals and 'confidential_description' not in cls.env['project.task']._fields:
            vals.pop('confidential_description')
        return cls.env['project.task'].create(
            {'name': name, 'project_id': (project or cls.project).id, **vals})

    def _mails(self, project=None):
        # the summary is not attached to the project record (no chatter), so match on the subject
        return self.env['mail.mail'].search([
            ('subject', '=', f"สรุปโครงการประจำสัปดาห์: {(project or self.project).name}")])

    def _send(self, project=None):
        """Run the sender once; return the mail(s) it queued (empty when skipped)."""
        project = project or self.project
        before = self._mails(project)
        project._send_weekly_summary_one(self.env.ref('serichai_project_ai.mail_template_weekly_summary'))
        return self._mails(project) - before

    # -- reading the email body -------------------------------------------
    @staticmethod
    def _squash(element):
        """Visible text of an element, comments left out, whitespace collapsed."""
        return ' '.join(' '.join(element.xpath('.//text()')).split())

    def _body(self, mail):
        """(parsed body, its visible text) of one queued mail."""
        self.assertEqual(len(mail), 1, "exactly one mail must be queued")
        tree = html.fromstring(str(mail.body_html))
        return tree, self._squash(tree)

    def _block(self, tree, text):
        """Text of the innermost cell holding a text node equal to `text`."""
        cells = tree.xpath('//td[.//text()[normalize-space()=$t] and not(.//table)]', t=text)
        self.assertTrue(cells, f"no cell with the text {text!r}")
        return self._squash(cells[0])

    def _stage_rows(self, tree):
        """Stage overview rows: [name, total, overdue, high]."""
        rows = []
        for tr in tree.xpath('//tr[not(.//table)]'):
            cells = [self._squash(cell) for cell in tr.xpath('./td|./th')]
            if len(cells) == 4 and all(cell.isdigit() for cell in cells[1:]):
                rows.append(cells)
        return rows

    def patch_run(self, **kwargs):
        """Patch `ai.connection._run` (isolates email/fallback from HTTP)."""
        return patch.object(type(self.env['ai.connection']), '_run', **kwargs)

    @staticmethod
    def dumps(data):
        return json.dumps(data, default=str)
