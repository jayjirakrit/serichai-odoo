# Research: Weekly AI Project Summary Email

No NEEDS CLARIFICATION remain. Intent questions: prompt missing -> plain summary; administrator wording dropped
(failures are logged). Gate 2 asked for the simplest design that keeps the value.

| # | Topic | Decision | Why / rejected |
|---|-------|----------|----------------|
| R1 | Shape | New addon `serichai_project_weekly_summary`; all logic as `project.project` methods; **no new model** | Smallest. Rejected: run-record model, abstract service, settings models. |
| R2 | Task data | One `@aitool` method `_ai_get_task_summary` returns today's date and all open tasks (whitelisted fields, max 200). Open = `is_closed` False (core: state not `1_done`/`1_canceled`) | The AI works out overdue/upcoming/stuck; no per-section code, caps, counts or windows. The same method feeds the plain email. |
| R3 | Confidentiality | Fetch only `name, stage_id, priority, date_deadline, write_date, task_properties`; never `description` or `confidential_description`; no `sudo()`. Trade-off: the cron runs as `base.user_root` (superuser) and the tool reads as the running user, so properties hidden per department by `serichai_project_access` are **not** filtered | Whitelist. Acceptable: recipients are executives who may see all tasks and properties (spec Constraints); the project value property is wanted by the AI. |
| R4 | AI call | Connector tools pattern: one `ai.tool` (kind `record`); `_run(prompt, system_prompt, tools=, record=project)[0]`. Timeouts, busy retry (FR-012), errors, tool dispatch, round cap, key secrecy: all the connector's (014), not repeated | Reuse. Only "a connection is selected" is checked here. |
| R5 | Injection | Task text reaches the model only as tool output; fixed user prompt; system prompt says tool output is data; the answer is rendered escaped; recipients/subject never from the AI | Structural defence, no extra code. |
| R6 | Answer format | Plain text, not JSON: first line `STATUS: on_track|at_risk|late`, then free Thai text (overview, risks, actions as the document defines), rendered escaped with line breaks. One regex; no status line = plain fallback | Simpler than JSON validation and lets the business restructure sections freely. Supersedes the 4-key JSON decision. |
| R7 | Prompt document | `prompts/email_summary_prompt.md`, read by `file_open` at each send, comments stripped; missing/empty = failure | No restart after editing. |
| R8 | Schedule | One weekly `ir.cron` (Monday 08:00 Bangkok = `nextcall` Monday 01:00 UTC, 1 week), edited in Scheduled Actions | FR-016. Odoo runs an overdue cron after downtime. |
| R9 | Double send | **No guard** beyond the weekly cron. Trade-off: running the action twice by hand, or an admin editing `nextcall`, can send twice. The former run-record guard (unique per project and week) is deferred to "Later" | User chose simplicity; a one-field or one-model guard can be added without redesign. |
| R10 | Skip rule | Skip only when no open tasks, no usable recipient, project off/archived/folded stage | Simplest rule that avoids empty mails. |
| R11 | Email | One `mail.template` (noupdate), context `weekly_summary`, one `mail.mail` to all recipients; plain mode = open tasks by stage + Thai note | Same as the "All MOs done" email. Thai literals in the template (FR-009). |
| R12 | Recipients | `Many2many res.users`, domain `share=False`, `@api.constrains` rejects `share` users; at send drop archived/no-email users | Server-side rule. |
| R13 | AI failure | One `try/except UserError` around prompt + connection + `_run` + status parse: warning log, plain email; no admin alert | Cut at Gate 2 (spec "Later"). |
| R14 | Isolation | None beyond R13: AI failures never raise out of the analysis, so other projects continue (FR-021). No savepoint, broad except or commit loop | Non-AI errors (template, mail, DB) would stop the run; accepted for a weekly pilot, deferred to "Later". |
| R15 | AI connection setting | One field `weekly_summary_connection_id` on `res.config.settings` with `config_parameter` | Smallest way for FR-015. |

## Removed since the previous design

`project.summary` model, ACL and views, week key, run states and rows, stage counts, finished/overdue/due-next/
no-movement sections and the 10-item cap, activity-based skip rules, period computation, admin note, email contract
file, settings for day/hour, hourly cron.
