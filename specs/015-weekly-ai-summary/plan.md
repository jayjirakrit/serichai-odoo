# Implementation Plan: Weekly AI Project Summary Email

**Branch**: `015-weekly-ai-summary` | **Date**: 2026-12-03 (simplified, Gate 2) | **Spec**: [spec.md](./spec.md)

**Input**: `spec.md`, `intent.md`. See [research.md](./research.md), [design.md](./design.md), [test-design.md](./test-design.md).

## Summary

New addon `serichai-odoo/serichai_project_weekly_summary/` (depends on `project`, `mail`, `serichai_ai_connector`),
**no new model**. A weekly `ir.cron` calls `project.project._cron_send_weekly_summaries()`. For each switched-on,
active, not-closed project with recipients and open tasks, `_send_weekly_summary_one` asks the AI connection (connector
tools pattern; provider handling is the connector's) to analyse the project: the `@aitool` method `_ai_get_task_summary` returns today's date and all open
tasks with whitelisted fields; the prompt document tells the AI to call it and answer in Thai text whose first line is the status rating. The same
method feeds the plain fallback (open tasks by stage + "AI unavailable" note). One `mail.mail` per project through
an editable template. AI failures are logged and never stop the other projects.

## Technical Context

**Language/Version**: Odoo 19.0, Python 3.12, XML, one Markdown prompt. No JS.

**Primary Dependencies**: `project`, `mail`, `serichai_ai_connector`; stdlib `re`.

**Storage**: PostgreSQL; two fields on `project.project`, one config parameter. No new table. No migration.

**Testing**: `TransactionCase`, post-install; AI via patched `ai.connection._run` or faked HTTP (014 `mock_http`);
11 TCs in one file. Gate: `cd odoo && ../.venv/bin/python3 odoo-bin --addons-path=addons,../muk_web_theme,../serichai-odoo -d serichai-test-012 -u serichai_project_weekly_summary --test-enable --test-tags /serichai_project_weekly_summary --stop-after-init`.

**Target Platform**: Odoo server (cron, outbound HTTPS via the connector, mail queue).

**Project Type**: Odoo addon, area `backend` only. Area `frontend` (`**/static/**`): **not used**.

**Performance Goals**: one AI conversation (2 rounds) per reported project per week.

**Constraints**: no `sudo()`; only whitelisted task fields (incl. properties, never description or `confidential_description`); at most 200 tasks; AI text escaped in the email.

**Scale/Scope**: 2 inherits, 1 tool record, 1 cron, 1 template, 2 view files, 1 prompt, 3 Python files.

## Constitution Check

| Principle / standard | Result |
|----------------------|--------|
| I Extend, never fork | Pass: `_inherit` only; no other addon edited. |
| II Odoo conventions | Pass: one file per inherited model, `<model>_views.xml`, `<model>_data.xml`, `self.env._`, `license`. |
| III Security by default | Pass: new fields and setting `groups="base.group_system"`; recipients constrained to internal users; no `sudo()`, no SQL; the tool runs as the calling user. No new model, so no ACL needed. |
| IV Test what you change | Pass: 11 TCs with negative access (TC-002, 003) and confidentiality (TC-004, 007). |
| V Spec first | Pass: design.md §4 and test-design §3 trace to the spec. |
| ORM rules | Pass: no commit, no broad except; one `except UserError`. |
| Quality gate | Pass: standard gate. |

## Project Structure

```text
specs/015-weekly-ai-summary/
├── intent.md  spec.md  plan.md  research.md  data-model.md  quickstart.md  design.md  test-design.md
├── contracts/weekly-summary-ai-api.md     # tool, answer, failure handling, email context
└── samples/weekly-summary-sample.html     # visual reference for the email (A normal, B fallback); reviewer notes inside

serichai-odoo/serichai_project_weekly_summary/
├── __init__.py  __manifest__.py
├── models/  __init__.py  project_project.py  res_config_settings.py
├── prompts/ email_summary_prompt.md
├── data/    ai_tool_data.xml  ir_cron_data.xml  mail_template_data.xml
├── views/   project_project_views.xml  res_config_settings_views.xml
├── i18n/    th.po
└── tests/   __init__.py  common.py  test_weekly_summary.py
```

**Structure Decision**: new addon, backend only, no model.

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| Fixed Thai text as literals in the template and Python (not English + `th.po`) | FR-009: Thai whatever the installed languages | English source shows English when `th_TH` is not loaded |

## API Contracts

- `contracts/weekly-summary-ai-api.md`: `project.project` -> `ai.connection._run`: tool result, prompt document,
  answer text format, failure handling, email context. Configuration (fields, setting, cron) is in `data-model.md`.
- Area `frontend`: no contract.

## Design Sketches

`design.md`. ## Test Design: `test-design.md`.
