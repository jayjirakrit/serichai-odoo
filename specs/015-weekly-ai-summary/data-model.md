# Data Model: Weekly AI Project Summary Email

Addon `serichai_project_weekly_summary`. **No new model.**

## Extended: `project.project`

| Field | Type | Notes |
|-------|------|-------|
| `weekly_summary_enabled` | Boolean | default False, `copy=False`, `groups="base.group_system"` (FR-001, FR-004) |
| `weekly_summary_user_ids` | Many2many `res.users` | relation `project_project_weekly_summary_user_rel` (`project_id`, `user_id`), domain `[('share', '=', False)]`, `copy=False`, `groups="base.group_system"` |

`@api.constrains('weekly_summary_user_ids')`: any `share` user -> `ValidationError` (FR-003).
Eligible project: `active`, enabled, `stage_id.fold` False. Methods: `_ai_get_task_summary` (`@aitool`),
`_weekly_summary_collect` (shared task query), `_weekly_summary_analysis`, `_weekly_summary_prompt`,
`_send_weekly_summary_one` (one project; also used by the manual button), `_cron_send_weekly_summaries`
(selects the projects and loops, one savepoint each).

## Extended: `res.config.settings`

`weekly_summary_connection_id` Many2one `ai.connection`, `groups="base.group_system"`,
`config_parameter='serichai_project_weekly_summary.ai_connection_id'` (FR-015). Empty/archived = AI unavailable.

## Data records (noupdate)

- `ai.tool` `ai_tool_task_summary`: name `get_project_task_summary`, kind `record`, model `project.project`,
  function `_ai_get_task_summary`.
- `ir.cron` `ir_cron_weekly_summary`: weekly, user `base.user_root`, first `nextcall` Monday 01:00 UTC (08:00 Bangkok).
- `mail.template` `mail_template_weekly_summary` (Thai, on `project.project`).

## Task data sent

Open task = non-archived, `is_closed` False (state not Done/Cancelled) and stage not folded (`project.task.type.fold`); no stage = open. Order: stage sequence, then deadline.

Whitelist: `name, stage_id, priority, date_deadline, write_date, task_properties`. Never `description` or `confidential_description`.

## Not stored

Task data, AI answer and run outcome are not stored (the log and the mail queue are the only trace). Prompt = module file.

## Access

Both `project.project` fields and the setting are admin-only (field `groups`); no new ACL or record rule is needed.
