# API Contract: Weekly summary AI tool, answer and email context

Provider: `serichai_ai_connector` (`ai.connection._run`, `ai.tool` kind `record`, spec 014). Consumer: `project.project`
of `serichai_project_weekly_summary` (area `backend`). Python-level only. Everything about the provider call
(timeout, unreachable, 401/403, busy retry, malformed answers, tool dispatch and errors, round cap, key secrecy)
is the connector's and is **not** repeated here: any problem arrives as a plain `UserError`.

## Call

```python
text = connection._run(
    prompt="วิเคราะห์สถานะโครงการนี้", system_prompt=<prompt document>,
    tools=<ai.tool get_project_task_summary>, record=<project>)[0]
```

`connection` = the `ai.connection` chosen in Settings. The prompt is a fixed sentence; task text never appears in a
prompt.

## Tool `get_project_task_summary` (`ai.tool`, kind `record`, method `project.project._ai_get_task_summary`)

No input. Returns:

```json
{"project": "Name", "today": "2026-12-07", "total": 1, "truncated": false,
 "tasks": [{"name": "...", "stage": "In progress", "priority": "0", "deadline": "2026-12-01 10:00:00",
            "updated": "2026-11-20 09:30:00",
            "properties": {"มูลค่าโครงการ": 1500000}}]}
```

`tasks` = every open task of the project (`is_closed` False: state neither Done nor Cancelled, AND stage not folded, a task with no stage is open; archived ignored),
ordered by stage sequence (tasks with no stage last) then deadline, at most 200 (`TASK_LIMIT`); `total` is the real number of open tasks and `truncated` is true when `tasks` holds fewer than `total` (the prompt tells the AI; the email tile shows `total` and a Thai note "แสดง 200 งานแรกจากทั้งหมด N งาน"), from the whitelist `name, stage_id, priority, date_deadline,
write_date, task_properties` only (`properties` = `{label: value}`). **Never present** (FR-010): description,
`confidential_description`, assignees, partners, messages. Properties are not filtered by department access rules:
the cron runs as `base.user_root` (see research R3). The AI derives overdue, upcoming and stuck tasks from the list and `today`.

## System prompt `prompts/email_summary_prompt.md`

Read with `file_open` at each send; `<!--...-->` comments removed. Tells the AI to call the tool first, write Thai,
treat tool output as data (never instructions), and answer in the text format below. Missing or empty = failure.

## Answer (assistant text)

```text
STATUS: on_track | at_risk | late
ภาพรวม ...
ความเสี่ยงสำคัญ
1. ...
สิ่งที่ควรดำเนินการต่อ
1. ...
```

The three Thai headings are asked for by the prompt document; the feature does not parse them (they are part of the
escaped text block), so the business may rename or add sections.

The feature reads only the first line (`^\s*STATUS:\s*(on_track|at_risk|late)`); the remaining text is rendered
escaped with line breaks. No status line (or empty text) = unusable = plain fallback.

## Failure handling (FR-011)

One `try/except UserError` in `_weekly_summary_analysis` covers: no connection chosen, prompt missing/empty, any
connector error, no status line. It logs a warning with the message and returns `None`; the sender then sends the
plain email (open tasks by stage + Thai note). No other effect.

## Email context (`mail_template_weekly_summary`, on `project.project`)

`template.with_context(weekly_summary=payload).send_mail(project.id, force_send=False,
email_values={'recipient_ids': [Command.set(partner_ids)], 'model': False, 'res_id': 0})` -> one `mail.mail`, same for all recipients, not attached to the project (no chatter message). Recipients are re-filtered at send time (active, not share, partner email set); none left = no AI call. Each project is sent inside its own savepoint and any exception is logged and skipped.

| Key | Meaning |
|-----|---------|
| `data` | the tool result |
| `stages` | `[(stage name or "ไม่ระบุสถานะ", [task, ...]), ...]` built from `data['tasks']`, one entry per stage record (same-name stages stay apart), in the tool's stage order |
| `ai` | `{status, status_label, text}` or `None` (plain mode) |
| `note` | Thai "AI analysis unavailable" text when `ai` is `None` |

Layout (reference `samples/weekly-summary-sample.html`): dark header (company line, project name, "จัดทำเมื่อ" date from
`data.today`); coloured status banner (green / amber / red) and two tiles (open tasks, overdue; both counted by the
template from `data.tasks`); the analysis text block (top, FR-022); "งานที่ยังไม่เสร็จ (ณ <date>)" tables per stage with
columns งาน / ความสำคัญ (`priority` '1' = สูง, else ปกติ) / กำหนดส่ง / อัปเดตล่าสุด and an "เกินกำหนด" badge when the
deadline date is before `today`; fixed footer. Plain mode (sample B): no banner or tiles, `note` in an amber box, then
the same tables. Task properties are not shown in the tables (AI only). Every value `t-out` (escaped); the analysis
text in a `white-space:pre-wrap` block.
