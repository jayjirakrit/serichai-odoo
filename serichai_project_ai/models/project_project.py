import logging
import re

from odoo import api, fields, models, tools
from odoo.exceptions import UserError, ValidationError
from odoo.tools import file_open

from odoo.addons.serichai_ai_connector.tools import aitool

_logger = logging.getLogger(__name__)

STATUS_LABELS = {
    'on_track': 'เป็นไปตามแผน (On track)',
    'at_risk': 'มีความเสี่ยง (At risk)',
    'late': 'ล่าช้า (Late)',
}
STATUS_LINE = re.compile(r'\s*STATUS:\s*(on_track|at_risk|late)[ \t]*\n?(.*)', re.S)
CONNECTION_PARAM = 'serichai_project_ai.ai_connection_id'
PROMPT_PATH = 'serichai_project_ai/prompts/email_summary_prompt.md'
AI_PROMPT = 'วิเคราะห์สถานะโครงการนี้'
AI_NOTE = 'ไม่สามารถวิเคราะห์ด้วย AI ได้ในสัปดาห์นี้'

TASK_FIELDS = ['name', 'stage_id', 'priority', 'date_deadline', 'write_date']  # whitelist  # TEMP: 'task_properties' disabled
TASK_LIMIT = 200
NO_STAGE_LABEL = 'ไม่มีขั้นตอน'

SUMMARY_TZ = 'Asia/Bangkok'
OVERVIEW_FIELDS = ['name', 'stage_id', 'priority', 'date_deadline']  # whitelist
HIGH_PRIORITIES = ('1', '2', '3')
DUE_SOON_DAYS = 7
ATTENTION_LIMIT = 10


class ProjectProject(models.Model):
    _inherit = 'project.project'

    weekly_summary_enabled = fields.Boolean(
        string="Weekly AI Summary", default=False, copy=False, groups='base.group_system')
    weekly_summary_user_ids = fields.Many2many(
        'res.users', 'project_project_weekly_summary_user_rel', 'project_id', 'user_id',
        string="Weekly Summary Recipients", domain="[('share', '=', False)]",
        copy=False, groups='base.group_system')

    @api.constrains('weekly_summary_user_ids')
    def _check_weekly_summary_user_ids(self):
        for project in self:
            portal = project.weekly_summary_user_ids.filtered('share')
            if portal:
                raise ValidationError(self.env._(
                    "Only internal users can receive the weekly summary: %(names)s.",
                    names=', '.join(portal.mapped('name'))))

    def _weekly_summary_open_domain(self):
        """The single rule for "open": non-archived, ``is_closed`` False (not Done, not Cancelled)
        AND stage not folded; a task with no stage is open."""
        return [('project_id', '=', self.id), ('is_closed', '=', False),
                '|', ('stage_id', '=', False), ('stage_id.fold', '=', False)]

    def _weekly_summary_collect(self):
        """Result of the AI tool: the open tasks, at most TASK_LIMIT."""
        self.ensure_one()
        domain = self._weekly_summary_open_domain()
        Task = self.env['project.task']
        tasks = Task.search_fetch(domain, TASK_FIELDS, limit=TASK_LIMIT, order='stage_id asc nulls last, date_deadline, id')
        total = len(tasks) if len(tasks) < TASK_LIMIT else Task.search_count(domain)
        # TEMP: task_properties disabled
        # rows = {r['id']: r for r in tasks.read(['task_properties'])}  # list of property dicts
        return {
            'project': self.name,
            'today': fields.Date.context_today(self).isoformat(),
            'total': total,
            'truncated': total > len(tasks),
            'tasks': [{
                'name': t.name,
                'stage': t.stage_id.name,
                'priority': t.priority,
                'deadline': t.date_deadline,
                'updated': t.write_date,
                # 'properties': {p['string']: p.get('value') for p in rows[t.id]['task_properties'] or []},
            } for t in tasks],
        }

    def _weekly_summary_overview(self, today):
        """Counts, stage rows and attention list over ALL open tasks (no TASK_LIMIT cap).
        ``today`` and the due dates are calendar dates in the timezone of the context."""
        self.ensure_one()
        tasks = self.env['project.task'].search_fetch(
            self._weekly_summary_open_domain(), OVERVIEW_FIELDS,
            order='stage_id asc nulls last, date_deadline, id')
        counts = {'total': 0, 'overdue': 0, 'due_soon': 0, 'high': 0}
        stages, attention = {}, []
        for task in tasks:
            due = task.date_deadline and fields.Datetime.context_timestamp(self, task.date_deadline).date()
            days = (due - today).days if due else None
            overdue = days is not None and days < 0
            due_soon = days is not None and 0 <= days <= DUE_SOON_DAYS
            high = task.priority in HIGH_PRIORITIES
            # keyed by record: same-name stages stay apart, in the search (stage) order
            stage = stages.setdefault(task.stage_id.id, {
                'name': task.stage_id.name or NO_STAGE_LABEL, 'total': 0, 'overdue': 0, 'high': 0})
            counts['total'] += 1
            counts['overdue'] += overdue
            counts['due_soon'] += due_soon
            counts['high'] += high
            stage['total'] += 1
            stage['overdue'] += overdue
            stage['high'] += high
            if overdue or due_soon or high:
                group = 0 if overdue else 1 if due_soon else 2
                # undated last; same date: high priority first; further ties keep the search order
                attention.append(((group, not due, due or today, not high), {
                    'name': task.name, 'stage': stage['name'], 'high': high,
                    'deadline': due.strftime('%d/%m/%Y') if due else False,
                    'days_overdue': -days if overdue else 0}))
        attention.sort(key=lambda pair: pair[0])
        return dict(counts, stages=list(stages.values()),
                    attention=[item for _key, item in attention[:ATTENTION_LIMIT]],
                    more=max(len(attention) - ATTENTION_LIMIT, 0))

    @aitool(input_schema={}, output_schema={
        'today': {'type': 'string'}, 'tasks': {'type': 'array'},
        'total': {'type': 'integer'}, 'truncated': {'type': 'boolean'}})
    def _ai_get_task_summary(self):
        """Open tasks of this project, as the current user, whitelisted fields only, at most
        TASK_LIMIT, ordered by stage sequence then deadline. Open = non-archived, not Done/Cancelled
        (``is_closed``) and not in a folded stage (the business moves tasks by stage, so the final
        stage is set Folded). ``total`` is the real number of open tasks, ``truncated`` tells that
        ``tasks`` holds fewer of them."""
        return self._weekly_summary_collect()

    def _weekly_summary_prompt(self):
        """The shipped prompt document, read at every send, `<!-- -->` comments removed."""
        try:
            with file_open(PROMPT_PATH, 'rb') as prompt_file:
                prompt = re.sub(r'<!--.*?-->', '', prompt_file.read().decode('utf-8'), flags=re.S).strip()
        except OSError:
            prompt = ''
        if not prompt:
            raise UserError(self.env._("The prompt document is missing or empty."))
        return prompt

    def _weekly_summary_analysis(self):
        """{'status', 'status_label', 'text'}, or None (the caller sends the plain summary)."""
        self.ensure_one()
        try:
            param = self.env['ir.config_parameter'].sudo().get_param(CONNECTION_PARAM)
            try:
                connection_id = int(param or 0)
            except ValueError:
                raise UserError(self.env._("The AI connection setting is invalid.")) from None
            connection = self.env['ai.connection'].browse(connection_id).exists()
            if not connection:
                raise UserError(self.env._("No AI connection is chosen for the weekly summary."))
            text = connection._run(  # timeouts, retry, errors, tool loop: the connector's job
                prompt=AI_PROMPT, system_prompt=self._weekly_summary_prompt(), record=self,
                tools=self.env.ref('serichai_project_ai.ai_tool_task_summary'))[0]
            match = STATUS_LINE.match(text or '')
            if not match:
                raise UserError(self.env._("The AI answer has no status line."))
        except UserError as error:
            _logger.warning("Weekly summary: no AI analysis for project %s: %s", self.id, error)
            return None
        return {'status': match[1], 'status_label': STATUS_LABELS[match[1]], 'text': match[2].strip()}

    def _weekly_summary_addresses(self, users):
        """Formatted, unique addresses; a partner may hold several, two users may share one."""
        addresses = {}
        for partner in users.partner_id:
            for email in tools.mail.email_normalize_all(partner.email):
                addresses.setdefault(email, tools.formataddr((partner.name or '', email)))
        return list(addresses.values())

    def _send_weekly_summary_one(self, template):
        """Queue one mail to all recipients; return the number of addresses in To (0 when skipped)."""
        self = self.with_context(tz=SUMMARY_TZ)  # the cron user has no timezone
        self.ensure_one()
        addresses = self._weekly_summary_addresses(self.weekly_summary_user_ids.filtered(
            lambda u: u.active and not u.share and u.partner_id.email))  # checked at send time
        if not addresses:
            return 0
        today = fields.Date.context_today(self)
        overview = self._weekly_summary_overview(today)
        if not overview['total']:
            return 0
        if True:  # TEMP: always skip the AI analysis, send the plain email only
            ai = None
        else:
            ai = self._weekly_summary_analysis()
        payload = dict(overview, today=today.strftime('%d/%m/%Y'), ai=ai, note=None if ai else AI_NOTE)
        # model/res_id cleared: the summary must not be posted in the project's chatter
        template.with_context(weekly_summary=payload).send_mail(
            self.id, force_send=False,
            email_values={'email_to': ', '.join(addresses), 'recipient_ids': [], 'email_cc': False,
                          'model': False, 'res_id': 0})
        return len(addresses)

    @api.model
    def _cron_send_weekly_summaries(self):
        template = self.env.ref('serichai_project_ai.mail_template_weekly_summary')
        # enabled, active projects not in a folded project stage (no stage counts as open)
        for project in self.search([('weekly_summary_enabled', '=', True),
                                    '|', ('stage_id', '=', False), ('stage_id.fold', '=', False)], order='id'):
            try:
                with self.env.cr.savepoint():  # one project's failure never loses the others' mails
                    project._send_weekly_summary_one(template)
            except Exception:  # noqa: BLE001 - isolation is the point
                _logger.exception("Weekly summary: sending failed for project %s", project.id)
