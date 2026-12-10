# Data Model: Executive-Friendly Project Summary Email

**No new model, field, relation table, config parameter or ACL.** Stored data is as in
`../015-weekly-ai-summary/data-model.md`; `project.project.weekly_summary_enabled` and `weekly_summary_user_ids` keep
their names, columns and `groups="base.group_system"` (FR-004, FR-005).

## Changed data records

- `mail.template` `mail_template_weekly_summary`: new `body_html`; subject unchanged.
- `ir.ui.view` `edit_project_weekly_summary`: fields on the main form instead of a notebook page.
- Module version `19.0.1.1.0` (post-migration reloads the template).

## Derived at send time (not stored)

Open task: as in 015 (non-archived, `is_closed` False, stage not folded or empty). `today` and every due date are
calendar dates in `Asia/Bangkok`; `d = due date - today`.

| Value | Rule |
|-------|------|
| overdue | `d < 0`; days overdue = `-d` |
| due soon | `0 <= d <= 7` |
| high priority | `priority` in `1`, `2`, `3` |
| no deadline | never overdue or due soon |
| key numbers | counts over all open tasks; a task counts in each number it matches |
| stage rows | one per stage record with open tasks, stage order (`sequence, id`), "no stage" last |
| attention | overdue, then due soon, then other high; once each; within a group by due date (undated last), same date high first; first 10, `more` = rest |

Shape passed to the template: see `contracts/weekly-summary-email-api.md`.
