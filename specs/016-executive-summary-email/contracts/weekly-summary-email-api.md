# API Contract Delta: Weekly summary email context and outgoing mail

Extends `specs/015-weekly-ai-summary/contracts/weekly-summary-ai-api.md`. The AI call, tool
`get_project_task_summary` (still at most 200 tasks), prompt, answer format and failure handling are unchanged. Only the
sections "Email context" and "Layout" are replaced. Python-level only; provider and consumer are area `backend`.

Conventions: per the constitution; Python values only; failures are logged, never shown in the email.

## `project.project._send_weekly_summary_one(template)` -> `int`

Callers unchanged (cron, `project.task.action_send_weekly_summary`). Returns the number of **addresses** in To
(FR-001), or `0` when nothing is sent: no eligible recipient with a usable address, or no open task.

## Template context `weekly_summary`

```json
{"today": "10/12/2026",
 "ai": null,
 "note": "ไม่สามารถวิเคราะห์ด้วย AI ได้ในสัปดาห์นี้",
 "total": 14, "overdue": 3, "due_soon": 4, "high": 2,
 "stages": [{"name": "To Do", "total": 9, "overdue": 2, "high": 1}],
 "attention": [{"name": "...", "stage": "To Do", "deadline": "05/12/2026", "days_overdue": 5, "high": false}],
 "more": 4}
```

| Key | Notes |
|-----|-------|
| `ai` | `{status, status_label, text}` or `None` (as 015) |
| `note` | set only when `ai` is `None` (FR-017) |
| `total, overdue, due_soon, high` | all open tasks (FR-007, FR-012) |
| `stages` | stage order; no-stage row named `ไม่มีขั้นตอน`, last |
| `attention` | 0-10 items; `deadline` is `False` when undated; `days_overdue` is `0` unless overdue |
| `more` | qualifying tasks beyond the 10 |

Removed: `data`, `stages` as task tables, task descriptions of any kind remain absent (FR-016).

## Layout (FR-006)

Header (name, `today`) -> AI banner and text, or the amber `note` -> four key numbers -> stage overview -> attention
list (or `ไม่มีงานเร่งด่วน`; `และอีก N งาน` when `more`) -> link `/mail/view?model=project.project&res_id=<id>` ->
unchanged footer. Without the context the body renders empty (install-time validation).

## `mail.mail` values

| Field | Value |
|-------|-------|
| `email_to` | `"Name" <a@x>, "Name" <b@x>` (normalized, unique) |
| `recipient_ids` | empty |
| `email_cc` | empty |
| `model`, `res_id` | empty (no chatter), as 015 |
| subject | `สรุปโครงการประจำสัปดาห์: <project>` |

## Consumer usage

- **backend** - `data/mail_template_data.xml`: reads only `ctx['weekly_summary']` and `object.name` / `object.id`;
  every value is printed with `t-out` (escaped).
