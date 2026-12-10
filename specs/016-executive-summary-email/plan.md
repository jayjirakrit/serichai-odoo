# Implementation Plan: Executive-Friendly Project Summary Email

**Branch**: `016-executive-summary-email` | **Date**: 2026-12-10 | **Spec**: [spec.md](./spec.md)

**Input**: `spec.md` (approved), `intent.md`. See [research.md](./research.md), [design.md](./design.md), [test-design.md](./test-design.md).

## Summary

Change in place in `serichai-odoo/serichai_project_ai/` (spec 015), **no new model, field or dependency**:

1. The sender builds the email from an overview of **all** open tasks (key numbers, stage rows, at most 10 attention
   tasks), with "today" in `Asia/Bangkok`. The AI tool keeps its 200-task cap.
2. One `mail.mail` per project with every address in `email_to` (replaces partner `recipient_ids`).
3. New compact Thai template body; a post-migration reloads the `noupdate` record.
4. The two project fields move under Planned Date; the notebook tab is removed.

**Deployment prerequisite** (research R3): databases checked here still have the module installed under its old name
`serichai_project_weekly_summary`. They need the one-off rename in design.md §4.2 before `-u`, or settings are not
carried over and a second cron, template and tab appear.

## Technical Context

**Language/Version**: Odoo 19.0, Python 3.12, XML/QWeb. No JS, no SCSS.

**Primary Dependencies**: `project`, `mail`, `serichai_ai_connector` (unchanged).

**Storage**: PostgreSQL; no schema change. Data migration `19.0.1.1.0` (template body only).

**Testing**: `TransactionCase`, post-install, `freezegun`. The 015 test class is fully commented out (0 tests run
today), so 016 brings its own tests. See `test-design.md`. Gate:
`cd odoo && ../.venv/bin/python3 odoo-bin --addons-path=addons,../muk_web_theme,../serichai-odoo -d serichai-test-012 -u serichai_project_ai --test-enable --test-tags /serichai_project_ai --stop-after-init`

**Target Platform**: Odoo server (cron, mail queue, SMTP relay of spec 008).

**Project Type**: Odoo addon, area `backend` only. Area `frontend` (`**/static/**`): **not used**.

**Performance Goals**: one extra uncapped task read (4 fields) per project per send.

**Constraints**: no `sudo()`, no SQL in module code; task fields limited to `name, stage_id, priority, date_deadline`;
the `if True:  # TEMP` AI override is not touched.

**Scale/Scope**: 1 model file, 1 template, 1 view, 1 migration, 1 manifest version, `th.po`, tests.

## Constitution Check

| Principle / standard | Result (same after Phase 1 design) |
|----------------------|------------------------------------|
| I Extend, never fork | Pass: only `serichai_project_ai`; `mail.mail` is used, not overridden. |
| II Odoo conventions | Pass: standard `migrations/<version>/post-migration.py`, inherited view. |
| III Security by default | Pass: fields keep `groups="base.group_system"` (ORM and view); no new model or ACL; no `sudo()`. |
| IV Test what you change | Pass: new tests, including positive and negative access cases. |
| V Spec first | Pass: design.md §4 and test-design.md §3 trace to the FRs. |
| Translate with `self.env._` / `th.po` | Deviation, see below (carried over from 015). |
| Quality gate | Pass, after the test database is renamed (quickstart §1). |

## Project Structure

```text
specs/016-executive-summary-email/
├── spec.md  intent.md  plan.md  research.md  data-model.md  quickstart.md  design.md  test-design.md
└── contracts/weekly-summary-email-api.md       # delta on the 015 contract

serichai-odoo/serichai_project_ai/
├── __manifest__.py                             # version 19.0.1.1.0
├── models/project_project.py                   # overview, recipients, payload
├── data/mail_template_data.xml                 # new body
├── views/project_project_views.xml             # fields on the main form
├── migrations/19.0.1.1.0/post-migration.py     # new
├── i18n/th.po                                  # drop the removed view term reference
└── tests/  __init__.py  common.py  test_summary_content.py  test_summary_email.py
            test_summary_delivery.py  test_summary_form.py     # test_weekly_summary.py removed

CLAUDE.md (repo root of the workspace)          # serichai_project_ai section updated
```

**Structure Decision**: modify the existing addon, backend only.

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|--------------------------------------|
| Fixed Thai text as literals in template and Python (not English + `th.po`) | FR-015: Thai whatever the installed languages; cron has no Thai user | English source would show English in the cron email |

## API Contracts

- `contracts/weekly-summary-email-api.md`: `project.project` -> mail template context and `mail.mail` values (delta on
  015; AI tool and answer format unchanged). Producer and consumer: area `backend`.
- Area `frontend`: no contract.

## Design Sketches

Key implementation snippets for review live in `design.md`.

## Test Design

Test cases, fixtures and coverage mapped to acceptance criteria live in `test-design.md`.
