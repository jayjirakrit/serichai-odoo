from lxml import etree

from odoo import Command
from odoo.exceptions import AccessError
from odoo.tests import Form, tagged

from .common import WeeklySummaryCase

FIELDS = ('weekly_summary_enabled', 'weekly_summary_user_ids')


@tagged('post_install', '-at_install', 'serichai_project_ai')
class TestSummaryForm(WeeklySummaryCase):
    """Project form (test-design 4.1.4)."""

    def _arch(self, user):
        view = self.env.ref('project.edit_project')
        return etree.fromstring(self.env['project.project'].with_user(user).get_view(view.id)['arch'])

    def test_tc040_fields_on_main_form(self):
        """TC-040: both fields follow Planned Date on the main form; the tab is gone."""
        arch = self._arch(self.env.ref('base.user_admin'))

        (date_node,) = arch.xpath("//field[@name='date']")
        switch = date_node.getnext()
        self.assertIsNotNone(switch, "nothing follows Planned Date")
        self.assertEqual(switch.get('name'), 'weekly_summary_enabled')
        self.assertEqual(switch.getnext().get('name'), 'weekly_summary_user_ids')
        self.assertFalse(arch.xpath("//notebook//field[@name='weekly_summary_enabled']"))
        self.assertFalse(arch.xpath("//page[@name='weekly_summary']"))

    def test_tc041_recipients_visibility(self):
        """TC-041: recipients show only when switched on; switching off keeps the list."""
        admin = self.env.ref('base.user_admin')
        (node,) = self._arch(admin).xpath("//field[@name='weekly_summary_user_ids']")
        self.assertFalse(node.xpath('ancestor::notebook'), "the recipients are not on the main form")
        self.assertEqual(node.get('invisible'), 'not weekly_summary_enabled')

        self.project.write({'weekly_summary_enabled': False, 'weekly_summary_user_ids': [Command.clear()]})
        project = self.project.with_user(admin)
        with Form(project, view='project.edit_project') as form:
            form.weekly_summary_enabled = True
            form.weekly_summary_user_ids.add(self.exec_unlisted)
        self.assertEqual(project.weekly_summary_user_ids, self.exec_unlisted)

        with Form(project, view='project.edit_project') as form:
            form.weekly_summary_enabled = False
        self.assertFalse(project.weekly_summary_enabled)
        self.assertEqual(project.weekly_summary_user_ids, self.exec_unlisted)

    def test_tc042_non_admin(self):
        """TC-042 (guard): a Project Manager neither sees, reads nor writes the fields."""
        arch = self._arch(self.user_pm)
        for name in FIELDS:
            self.assertFalse(arch.xpath(f"//field[@name='{name}']"), name)
        project = self.project.with_user(self.user_pm)
        for name, value in zip(FIELDS, (False, [Command.clear()])):
            with self.subTest(name):
                with self.assertRaises(AccessError):
                    project.read([name])
                with self.assertRaises(AccessError):
                    project.write({name: value})
