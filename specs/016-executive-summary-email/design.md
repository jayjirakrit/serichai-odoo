# Design: Executive-Friendly Project Summary Email

Spec: `spec.md` · Plan: `plan.md` · Contracts: `contracts/*.md` · Tests: `test-design.md`

## 1. Approach

Edit `serichai_project_ai` in place. The sender computes a small overview from all open tasks and hands it to the
rewritten mail template; the mail goes out as one message with every address in `email_to`. The two project fields
move to the main form. A post-migration reloads the `noupdate` template. Unchanged: cron, manual button, eligibility,
skip rules, subject, AI tool/prompt/analysis and the `if True:  # TEMP` override. No new model, field or JS.

## 2. Key decisions

| Decision | Choice | Why / trade-off |
|----------|--------|-----------------|
| One shared mail | `mail.mail.email_to`, not `recipient_ids` | Core sends one message; no override. Relay refusals of single addresses are silent |
| Template update | post-migration re-imports the data file in `init` mode | `-u` skips it otherwise; overwrites manual edits of this template |
| Numbers | separate uncapped read of 4 fields | AI tool stays capped at 200 |
| Time | `tz='Asia/Bangkok'` context on the sender | OdooBot has no tz; deadlines are datetimes |
| High priority | `priority` 1, 2 or 3 | Any starred task; 015 treated only `1` as high |
| Link | `/mail/view` | Handles login and access; non-members land on Discuss |
| Attention layout | two-line blocks, not a 4-column table | Phone width |
| High marker on a line | shown | Explains why a task due later is listed |

## 3. Flow

```text
cron (each project, savepoint) | admin button
 -> _send_weekly_summary_one (tz Bangkok)
      no usable address -> 0        no open task -> 0
      overview -> ai (None while TEMP override) -> note if None
      send_mail(force_send=False): one mail.mail, email_to = all
 -> mail queue -> one SMTP message, N recipients
errors: AI -> note (unchanged) · other -> cron logs and goes on · button -> error dialog
running twice sends twice (unchanged, spec 015 R9)
```

## 4. Key files

| Requirements | Key files |
|--------------|-----------|
| FR-007..012 | `models/project_project.py` |
| FR-001, FR-002 | `models/project_project.py` |
| FR-006, FR-013..017, NFR-001 | `data/mail_template_data.xml`, `models/project_project.py` |
| FR-003, FR-004 | `views/project_project_views.xml` |
| FR-005 | `migrations/19.0.1.1.0/post-migration.py`, rename SQL |

Paths are relative to `serichai-odoo/serichai_project_ai/`. Area `frontend`: not applicable, no `**/static/**` file.

### 4.1 backend

#### models/project_project.py: overview — FR-007..012
```python
AI_NOTE = 'ไม่สามารถวิเคราะห์ด้วย AI ได้ในสัปดาห์นี้'
SUMMARY_TZ = 'Asia/Bangkok'
OVERVIEW_FIELDS = ['name', 'stage_id', 'priority', 'date_deadline']  # whitelist
HIGH_PRIORITIES = ('1', '2', '3')
DUE_SOON_DAYS = 7
ATTENTION_LIMIT = 10

def _weekly_summary_open_domain(self):  # shared with the AI tool query
    return [('project_id', '=', self.id), ('is_closed', '=', False),
            '|', ('stage_id', '=', False), ('stage_id.fold', '=', False)]
```
**Check**: `_weekly_summary_collect` uses this domain and returns the same dict (no task records needed now).
**Tests**: TC-010

#### models/project_project.py: send — FR-001, FR-002, FR-015
```python
def _weekly_summary_addresses(self, users):
    """Formatted, unique addresses; a partner may hold several, two users may share one."""
    addresses = {}
    for partner in users.partner_id:
        for email in tools.mail.email_normalize_all(partner.email):
            addresses.setdefault(email, tools.formataddr((partner.name or '', email)))
    return list(addresses.values())

def _send_weekly_summary_one(self, template):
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
```
**Check**: the four override lines are identical to today's; `itertools.groupby` import and old grouping go.
**Tests**: TC-020, TC-021, TC-022, TC-023, TC-024, TC-025, TC-026

#### data/mail_template_data.xml: body, top part — FR-006, FR-007, FR-014, FR-015, FR-017
```xml
<t t-if="ctx.get('weekly_summary')">
<t t-set="s" t-value="ctx['weekly_summary']"/>
<table width="100%" cellspacing="0" cellpadding="0" style="max-width:600px;margin:0 auto;...">
  <!-- header as today: project name, "จัดทำเมื่อ:" s['today'] -->
  <t t-if="s['ai']"><!-- status banner and AI text rows as today --></t>
  <tr t-else=""><td><div style="background-color:#fffbeb;..." t-out="s['note']"/></td></tr>
  <tr><td style="padding:14px 12px 0">
    <table width="100%" cellspacing="4" cellpadding="0"><tr>
      <t t-foreach="[(s['total'], 'งานที่ยังไม่เสร็จ'), (s['overdue'], 'เกินกำหนด'),
                     (s['due_soon'], 'ครบกำหนดใน 7 วัน'), (s['high'], 'ความสำคัญสูง')]" t-as="kpi">
        <td width="25%" align="center" style="background-color:#f9fafb;border:1px solid #e5e7eb">
          <div style="font-size:24px;font-weight:bold" t-out="kpi[0]"/>
          <div style="font-size:11px;color:#6b7280" t-out="kpi[1]"/>
        </td>
      </t>
    </tr></table>
  </td></tr>
```
**Check**: key numbers are outside the `ai` branch (today they are inside it).
**Tests**: TC-030, TC-031, TC-032, TC-036

#### data/mail_template_data.xml: body, lower part — FR-008..011, FR-013, FR-016
```xml
  <tr><td style="padding:14px 20px 0">
    <table width="100%" cellspacing="0" cellpadding="4">
      <tr><th align="left">ขั้นตอน</th><th>ทั้งหมด</th><th>เกินกำหนด</th><th>สำคัญสูง</th></tr>
      <tr t-foreach="s['stages']" t-as="stage">
        <td t-out="stage['name']"/><td align="center" t-out="stage['total']"/>
        <td align="center" t-out="stage['overdue']"/><td align="center" t-out="stage['high']"/>
      </tr>
    </table>
  </td></tr>
  <tr><td style="padding:14px 20px 4px;font-size:16px;font-weight:bold">งานที่ต้องติดตาม</td></tr>
  <tr t-if="not s['attention']"><td style="padding:0 20px">ไม่มีงานเร่งด่วน</td></tr>
  <tr t-foreach="s['attention']" t-as="task"><td style="padding:6px 20px;border-bottom:1px solid #f3f4f6">
    <div style="font-size:13px" t-out="task['name']"/>
    <div style="font-size:11px;color:#6b7280">
      <t t-out="task['stage']"/> ·
      <t t-if="task['deadline']">กำหนดเสร็จ <t t-out="task['deadline']"/></t>
      <t t-else="">ไม่มีกำหนดเสร็จ</t>
      <span t-if="task['days_overdue']" style="color:#b91c1c"> · เกินกำหนด <t t-out="task['days_overdue']"/> วัน</span>
      <span t-if="task['high']" style="color:#dc2626"> · สำคัญสูง</span>
    </div>
  </td></tr>
  <tr t-if="s['more']"><td style="padding:6px 20px">และอีก <t t-out="s['more']"/> งาน</td></tr>
  <tr><td style="padding:14px 20px"><a t-att-href="'/mail/view?model=project.project&amp;res_id=%s' % object.id">เปิดโครงการในระบบ ERP</a></td></tr>
  <!-- footer row unchanged -->
</table>
</t>
```
**Check**: no `description`, no per-task table, no "อัปเดตล่าสุด", no truncation note.
**Tests**: TC-030, TC-033, TC-034, TC-035, TC-037

#### views/project_project_views.xml — FR-003, FR-004
```xml
<field name="inherit_id" ref="project.edit_project"/>
<field name="arch" type="xml">
    <xpath expr="//field[@name='date']" position="after">
        <field name="weekly_summary_enabled" groups="base.group_system"/>
        <field name="weekly_summary_user_ids" widget="many2many_tags" groups="base.group_system"
               domain="[('share', '=', False)]" invisible="not weekly_summary_enabled"/>
    </xpath>
</field>
```
**Check**: record id kept, so the upgrade replaces the tab. Remove its page-title reference from `i18n/th.po`.
**Tests**: TC-040, TC-041, TC-042

#### migrations/19.0.1.1.0/post-migration.py — FR-006
```python
from odoo import SUPERUSER_ID, api
from odoo.tools import convert_file


def migrate(cr, version):
    """The template is noupdate, so `-u` skips it: import the file again in init mode (same record)."""
    env = api.Environment(cr, SUPERUSER_ID, {})
    convert_file(env, 'serichai_project_ai', 'data/mail_template_data.xml', None,
                 mode='init', noupdate=True)
```
**Check**: `__manifest__.py` version becomes `19.0.1.1.0`.
**Tests**: TC-038

### 4.2 Config & infra: one-off rename of an old installation — FR-005

Not module code. Run once, server stopped, database backed up, only where the old name is installed.

```sql
BEGIN;
DELETE FROM ir_model_data WHERE module='base' AND name='module_serichai_project_ai';
DELETE FROM ir_module_module WHERE name='serichai_project_ai' AND state <> 'installed';
UPDATE ir_module_module SET name='serichai_project_ai' WHERE name='serichai_project_weekly_summary';
UPDATE ir_model_data SET name='module_serichai_project_ai'
 WHERE module='base' AND name='module_serichai_project_weekly_summary';
UPDATE ir_model_data SET module='serichai_project_ai' WHERE module='serichai_project_weekly_summary';
UPDATE ir_config_parameter SET key='serichai_project_ai.ai_connection_id'
 WHERE key='serichai_project_weekly_summary.ai_connection_id';
COMMIT;
```
**Check**: afterwards `-u serichai_project_ai`; one cron, one template, no tab, same recipients (try on a copy first).
**Tests**: none (quickstart §1)

### 4.3 Algorithms / business rules

#### models/project_project.py: `_weekly_summary_overview` — FR-007..012
```python
def _weekly_summary_overview(self, today):
    """Counts, stage rows and attention list over ALL open tasks (no 200 cap)."""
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
        stage = stages.setdefault(task.stage_id.id, {
            'name': task.stage_id.name or NO_STAGE_LABEL, 'total': 0, 'overdue': 0, 'high': 0})
        for row, keys in ((counts, ('total', 'overdue', 'due_soon', 'high')), (stage, ('total', 'overdue', 'high'))):
            flags = {'total': True, 'overdue': overdue, 'due_soon': due_soon, 'high': high}
            for key in keys:
                row[key] += flags[key]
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
```
**Tests**: TC-001, TC-002, TC-003, TC-004, TC-005, TC-006, TC-007, TC-008, TC-009, TC-010

## 5. Data & contracts touched

- Context and mail values: `contracts/weekly-summary-email-api.md`
- Derived values and rules: `data-model.md` (no schema change)

## 6. Risks, gaps & mismatches

- **Old module name** in installed databases (research R3). Skipping §4.2 gives duplicate sends or no change.
- A mail relay refusing one address is not reported in Odoo (mail shows as sent).
- Recipients without read access to the project are sent to Discuss by the link, with no explanation.
- Stage names are read in `en_US` by the cron and in the admin's language on a manual send.
- The template migration overwrites any manual edit made to this email template.
- Reply-all also addresses the system's Reply-To (sender/catchall) address.
- The footer still mentions AI and "every Monday", also on a manual send (unchanged, out of scope).
- While the AI override is in place the AI layout is only covered by rendering tests.

## 7. Open questions

1. Is production running the module under the old name `serichai_project_weekly_summary` (then §4.2 applies there)?
2. "High priority": any starred task (Medium, High, Urgent), as designed, or only High and Urgent?
3. Dates are shown as `dd/mm/yyyy` in the Christian era. Is the Buddhist year wanted?
