from odoo import models
from odoo.exceptions import AccessError, UserError


class ProjectTask(models.Model):
    _inherit = 'project.task'

    def action_send_weekly_summary(self):
        """Task kanban button (admins): queue the weekly summary of the one project being viewed now.
        Ignores the project's weekly switch (an admin asked) but not recipients, open tasks or AI/fallback rules."""
        if not self.env.user.has_group('base.group_system'):
            raise AccessError(self.env._("Only administrators can send the weekly summary."))
        context = self.env.context
        project_id = context.get('default_project_id')
        if not project_id and not self and context.get('active_model') == 'project.project':
            project_id = context.get('active_id')
        projects = self.env['project.project'].browse(project_id) if project_id else self.project_id
        if len(projects) != 1 or not projects.exists():
            raise UserError(self.env._("Open a single project's task board to send its summary."))
        template = self.env.ref('serichai_project_weekly_summary.mail_template_weekly_summary')
        with self.env.cr.savepoint():
            count = projects._send_weekly_summary_one(template)
        if count:
            title, message, kind = (
                self.env._("Summary queued"),
                self.env._("The summary of %(project)s was queued for %(count)s recipient(s).",
                           project=projects.name, count=count),
                'success')
        else:
            title, kind = self.env._("Nothing sent"), 'warning'
            message = self.env._(
                "Nothing was sent for %(project)s: it needs open tasks and at least one recipient "
                "who is active, internal and has an email address.", project=projects.name)
        return {'type': 'ir.actions.client', 'tag': 'display_notification',
                'params': {'title': title, 'message': message, 'type': kind, 'sticky': False}}
