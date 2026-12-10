from unittest.mock import patch

from odoo import Command, tools
from odoo.exceptions import AccessError, ValidationError
from odoo.tests import new_test_user, tagged

from .common import WeeklySummaryCase


@tagged('post_install', '-at_install', 'serichai_project_ai')
class TestSummaryDelivery(WeeklySummaryCase):
    """One shared mail per project (test-design 4.1.3). SMTP is never opened."""

    def _user(self, login, email):
        return new_test_user(self.env, login=login, email=email, groups='base.group_user')

    def _addresses(self, mail):
        """Sorted bare addresses of the To field, duplicates kept."""
        return sorted(address.lower() for address in tools.email_split(mail.email_to))

    def _send_count(self, project=None):
        template = self.env.ref('serichai_project_ai.mail_template_weekly_summary')
        return (project or self.project)._send_weekly_summary_one(template)

    def _manual(self, project=None, user=None):
        """Press the task kanban button on one project's board."""
        tasks = self.env['project.task'].with_user(user or self.env.ref('base.user_admin'))
        return tasks.with_context(default_project_id=(project or self.project).id).action_send_weekly_summary()

    def _assert_shared(self, mail, addresses):
        self.assertEqual(len(mail), 1)
        self.assertEqual(self._addresses(mail), addresses)
        self.assertFalse(mail.recipient_ids)
        self.assertFalse(mail.email_cc)
        self.assertFalse(mail.model)
        self.assertFalse(mail.res_id)

    def test_tc020_one_mail_weekly_and_manual(self):
        """TC-020: cron and button each queue one mail with the three addresses in To."""
        third = self._user('ws_exec_c', 'c@example.com')
        self.project.weekly_summary_user_ids = [Command.link(third.id)]
        self._task('open')
        addresses = ['a@example.com', 'b@example.com', 'c@example.com']

        self.env['project.project']._cron_send_weekly_summaries()

        weekly = self._mails()
        self._assert_shared(weekly, addresses)

        result = self._manual()

        self._assert_shared(self._mails() - weekly, addresses)
        self.assertEqual(result['params']['type'], 'success')
        self.assertIn('3 recipient(s)', result['params']['message'])
        self.assertEqual(self._send_count(), 3)

    def test_tc021_one_message_to_all(self):
        """TC-021: the core pipeline builds one message with every address in To and envelope."""
        self._task('open')
        mail = self._send()
        outgoing = mail._prepare_outgoing_list()
        self.assertEqual(len(outgoing), 1)
        (email,) = outgoing
        server = self.env['ir.mail_server']
        message = server._build_email__(
            email_from='erp@example.com', email_to=email['email_to'],
            subject=email['subject'], body=email['body'], subtype='html')
        addresses = {'a@example.com', 'b@example.com'}
        smtp_to = server.with_context(
            send_validated_to=email['email_to_normalized'])._prepare_smtp_to_list(message, None)
        self.assertEqual(set(smtp_to), addresses)
        self.assertTrue(all(a in message['To'] for a in addresses))

    def test_tc022_ineligible_and_duplicates(self):
        """TC-022: only eligible, usable addresses are in To; a shared one appears once."""
        no_email = self._user('ws_no_email', 'gone@example.com')
        unparsable = self._user('ws_unparsable', 'bad@example.com')
        turned_portal = self._user('ws_turned', 'turned@example.com')
        shared_1 = self._user('ws_shared_1', 'Shared@Example.com')
        shared_2 = self._user('ws_shared_2', 'shared@example.com')
        self.project.weekly_summary_user_ids = [Command.link(user.id) for user in (
            self.exec_archived, no_email, unparsable, turned_portal, shared_1, shared_2)]
        # made ineligible after being listed: eligibility is checked at send time
        no_email.partner_id.email = False
        unparsable.partner_id.email = 'not-an-address'
        turned_portal.group_ids = [Command.set(self.env.ref('base.group_portal').ids)]
        self.assertTrue(turned_portal.share, "precondition: the user is now a portal user")
        self._task('open')

        mail = self._send()

        self._assert_shared(mail, ['a@example.com', 'b@example.com', 'shared@example.com'])
        self.assertNotIn('not-an-address', mail.email_to)

    def test_tc022_partner_with_several_addresses(self):
        """TC-022 (design 4.1): each address of a partner is used and counted."""
        double = self._user('ws_double', 'one@example.com')
        double.partner_id.email = 'one@example.com, two@example.com'
        self.project.weekly_summary_user_ids = [Command.set(double.ids)]
        self._task('open')

        self.assertEqual(self._send_count(), 2)

        self._assert_shared(self._mails(), ['one@example.com', 'two@example.com'])

    def test_tc023_two_projects(self):
        """TC-023: each project gets its own mail to its own recipients."""
        other = self.env['project.project'].create({
            'name': 'Beta',
            'stage_id': self.project_stage_open.id,
            'weekly_summary_enabled': True,
            'weekly_summary_user_ids': [Command.set(self.exec_unlisted.ids)],
        })
        self._task('open')
        self._task('open too', project=other)

        self.env['project.project']._cron_send_weekly_summaries()

        self._assert_shared(self._mails(), ['a@example.com', 'b@example.com'])
        self._assert_shared(self._mails(other), ['u@example.com'])

    def test_tc024_no_recipient(self):
        """TC-024: no recipient, or no usable address, sends nothing and warns."""
        self._task('open')
        unparsable = self._user('ws_unparsable', 'bad@example.com')
        unparsable.partner_id.email = 'not-an-address'
        for label, users in (('empty list', self.env['res.users']), ('unparsable only', unparsable)):
            with self.subTest(label):
                self.project.weekly_summary_user_ids = [Command.set(users.ids)]
                self.assertEqual(self._send_count(), 0)
                self.assertEqual(self._manual()['params']['type'], 'warning')
                self.assertFalse(self._mails())

    def test_tc025_no_open_task(self):
        """TC-025 (guard): only done and folded-stage tasks sends nothing."""
        self._task('done', stage=self.done, state='1_done')
        self._task('folded', stage=self.folded_task_stage)

        self.assertEqual(self._send_count(), 0)

        self.assertFalse(self._mails())

    def test_tc026_rules_kept(self):
        """TC-026 (guard): cron skip rules and the admin-only button are unchanged."""
        Project = self.env['project.project']
        skipped = Project.create([{
            'name': name,
            'weekly_summary_enabled': True,
            'weekly_summary_user_ids': [Command.set(self.recipients.ids)],
            'stage_id': self.project_stage_open.id,
            **vals,
        } for name, vals in (
            ('Off', {'weekly_summary_enabled': False}),
            ('Archived', {'active': False}),
            ('Closed', {'stage_id': self.project_stage_folded.id}),
        )])
        for project in skipped:
            self._task('open', project=project)

        Project._cron_send_weekly_summaries()

        for project in skipped:
            self.assertFalse(self._mails(project), project.name)
        off = skipped[0]
        with self.assertRaises(AccessError):
            self._manual(project=off, user=self.user_pm)
        self.assertFalse(self._mails(off))
        self.assertEqual(self._manual(project=off)['params']['type'], 'success')
        self.assertEqual(len(self._mails(off)), 1)

    def test_portal_user_rejected(self):
        """Spec 015 rule (guard): only internal users can be recipients."""
        project = self.project.with_user(self.env.ref('base.user_admin'))
        with self.assertRaises(ValidationError):
            project.write({'weekly_summary_user_ids': [Command.link(self.user_portal.id)]})
        self.assertEqual(project.weekly_summary_user_ids, self.recipients)
        project.write({'weekly_summary_user_ids': [Command.set(self.exec_a.ids)]})
        self.assertEqual(project.weekly_summary_user_ids, self.exec_a)

    def test_cron_isolates_one_failure(self):
        """Spec 015 rule (guard): a failing project loses its own mail only, the next one is sent."""
        second = self.env['project.project'].create({
            'name': 'Beta',
            'stage_id': self.project_stage_open.id,
            'weekly_summary_enabled': True,
            'weekly_summary_user_ids': [Command.set(self.recipients.ids)],
        })
        self._task('open')
        self._task('open too', project=second)
        first = self.project
        self.assertLess(first.id, second.id, "precondition: the failing project is sent first")
        Project = type(self.env['project.project'])
        send = Project._send_weekly_summary_one

        def fail_after_queueing_first(project, template):
            count = send(project, template)
            if project == first:
                raise ValueError('boom')
            return count

        with patch.object(Project, '_send_weekly_summary_one', autospec=True,
                          side_effect=fail_after_queueing_first), \
                self.assertLogs('odoo.addons.serichai_project_ai.models.project_project', 'ERROR'):
            self.env['project.project']._cron_send_weekly_summaries()

        self.assertFalse(self._mails(first), "the failed project's mail must be rolled back")
        self.assertEqual(len(self._mails(second)), 1)
