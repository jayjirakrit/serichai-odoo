# Tasks: Executive-Friendly Project Summary Email

**Input**: `spec.md`, `plan.md`, `design.md`, `test-design.md`, `research.md`, `data-model.md`,
`contracts/weekly-summary-email-api.md`, `quickstart.md`

**Area**: all tasks are `backend` (no `**/static/**` file). `M` = `serichai-odoo/serichai_project_ai`.

**Gate**: `cd odoo && ../.venv/bin/python3 odoo-bin --addons-path=addons,../muk_web_theme,../serichai-odoo -d serichai-test-012 -u serichai_project_ai --test-enable --test-tags /serichai_project_ai --stop-after-init`

**Fixed decisions (Gate 2)**: high priority = `priority` `1`, `2` or `3`; dates `dd/mm/yyyy`, Christian era; production
does not have the old module name (rename is for local databases only). Do not touch the
`if True:  # TEMP` AI override.

## Phase 1: Setup

- [X] T001 Rename the old installation in the local test database `serichai-test-012` using the SQL in
  `serichai-odoo/specs/016-executive-summary-email/design.md` §4.2 (`quickstart.md` §1).
  **Ask the user for approval first**; back up the database, no server running on it. `serichai-db` is renamed only if
  the user asks for it too.
  Verify: `serichai_project_ai` is `installed` and no `serichai_project_weekly_summary` row remains in `ir_module_module`.

## Phase 2: Foundational

- [X] T002 In `serichai-odoo/serichai_project_ai/tests/`: delete the fully commented-out `test_weekly_summary.py`, add
  `_send(project=None)` to `WeeklySummaryCase` in `common.py` (calls `_send_weekly_summary_one`, returns the queued
  mail), and set `__init__.py` to import `test_summary_content`, `test_summary_email`, `test_summary_delivery`,
  `test_summary_form` (add each import as its file is created if the module must load in between).
  Verify: module tests load without import errors.

## Phase 3: US1 - Read the project's situation at a glance (P1) - MVP

**Goal**: compact Thai email with key numbers, stage overview, attention list and project link.
**Independent test**: send for a project with tasks of every kind and compare with a hand count.

### Tests

- [X] T003 [P] [US1] Write `serichai-odoo/serichai_project_ai/tests/test_summary_content.py`: TC-001, TC-002, TC-003,
  TC-004, TC-005, TC-006, TC-007, TC-008, TC-009, TC-010 (reference: `test-design.md` §5.1).
  Verify: tests exist and fail before implementation.
- [X] T004 [P] [US1] Write `serichai-odoo/serichai_project_ai/tests/test_summary_email.py`: TC-030, TC-031, TC-032,
  TC-033, TC-034, TC-035, TC-036, TC-037, TC-038 (reference: `test-design.md` §5.2).
  Verify: tests exist and fail before implementation.

### Implementation

- [X] T005 [US1] In `serichai-odoo/serichai_project_ai/models/project_project.py` add the constants
  (`SUMMARY_TZ='Asia/Bangkok'`, `OVERVIEW_FIELDS=['name','stage_id','priority','date_deadline']`,
  `HIGH_PRIORITIES=('1','2','3')`, `DUE_SOON_DAYS=7`, `ATTENTION_LIMIT=10`), `_weekly_summary_open_domain()` (reused by
  `_weekly_summary_collect`, which keeps its 200 cap and returned dict) and `_weekly_summary_overview(today)` per
  `design.md` §4.1 and §4.3. Depends on T003. Verify: TC-001..TC-008 and TC-010 pass.
- [X] T006 [US1] In the same `models/project_project.py`, change `_send_weekly_summary_one`: apply
  `tz=SUMMARY_TZ`, skip when the overview total is 0, pass the payload of `contracts/weekly-summary-email-api.md`
  (`today` as `dd/mm/yyyy`; `note` only when `ai` is `None`), and set
  `AI_NOTE = 'ไม่สามารถวิเคราะห์ด้วย AI ได้ในสัปดาห์นี้'` (FR-017). Keep the four override lines identical; remove the
  old per-stage task grouping and the `groupby` import. Depends on T005. Verify: payload keys match the contract.
- [X] T007 [US1] Rewrite `body_html` in `serichai-odoo/serichai_project_ai/data/mail_template_data.xml` per
  `design.md` §4.1 (top and lower parts): header, AI rows or note, four key numbers (outside the `ai` branch), stage
  table, attention list with `ไม่มีงานเร่งด่วน` and `และอีก N งาน`, link
  `/mail/view?model=project.project&res_id=<id>`, existing footer; `t-out` only; body empty without context; subject
  and record id unchanged; max width 600px (NFR-001). Depends on T004, T006.
  Verify: TC-009 and TC-030..TC-037 pass.
- [X] T008 [US1] Add `serichai-odoo/serichai_project_ai/migrations/19.0.1.1.0/post-migration.py` (re-import
  `data/mail_template_data.xml` with `convert_file(..., mode='init', noupdate=True)`) and set `version` to
  `19.0.1.1.0` in `serichai-odoo/serichai_project_ai/__manifest__.py`. Depends on T007. Verify: TC-038 passes.

**Checkpoint**: US1 is usable on its own (separate copies per recipient still).

## Phase 4: US2 - Share one email among all recipients (P2)

**Goal**: one message with all eligible recipients in To.
**Independent test**: three recipients, one send, one mail showing three addresses.

### Tests

- [X] T009 [US2] Write `serichai-odoo/serichai_project_ai/tests/test_summary_delivery.py`: TC-020, TC-021, TC-022,
  TC-023, TC-024, TC-025, TC-026 (reference: `test-design.md` §5.3).
  Verify: tests exist and fail before implementation (TC-025 and TC-026 guard existing rules and may already pass).

### Implementation

- [X] T010 [US2] In `serichai-odoo/serichai_project_ai/models/project_project.py` add
  `_weekly_summary_addresses(users)` (normalized, unique, formatted) and send with
  `email_values={'email_to': ', '.join(addresses), 'recipient_ids': [], 'email_cc': False, 'model': False, 'res_id': 0}`;
  return `0` when there is no usable address, else the address count. Depends on T006, T009.
  Verify: TC-020..TC-026 pass.

## Phase 5: US3 - Set up the summary on the main project form (P3)

**Goal**: switch and recipients under Planned Date; tab removed; administrators only.
**Independent test**: as administrator switch on and add a recipient without changing tab; as another user see neither.

### Tests

- [X] T011 [P] [US3] Write `serichai-odoo/serichai_project_ai/tests/test_summary_form.py`: TC-040, TC-041, TC-042
  (reference: `test-design.md` §5.4).
  Verify: tests exist and fail before implementation (TC-042 guards existing access and may already pass).

### Implementation

- [X] T012 [US3] In `serichai-odoo/serichai_project_ai/views/project_project_views.xml` (same record id) replace the
  notebook page with the two fields after `//field[@name='date']`, both `groups="base.group_system"`, recipients
  `widget="many2many_tags"`, `domain="[('share', '=', False)]"`, `invisible="not weekly_summary_enabled"`; remove the
  page-title reference from `serichai-odoo/serichai_project_ai/i18n/th.po`. Depends on T011.
  Verify: TC-040..TC-042 pass.

## Phase 6: Polish

- [X] T013 [P] Update the `serichai_project_ai` section of `CLAUDE.md` (workspace root): one mail with all addresses in
  `email_to`, new email content, fields on the main form, migration, new test files, old-module rename note.
  Verify: section matches the code.
- [X] T014 Run the gate command above. Depends on T001 and all implementation tasks.
  Verify: 0 failures, non-zero test count, post-migration `19.0.1.1.0` in the log on first upgrade.
- [ ] T015 Walk through `quickstart.md` §3 and, with the user's approval and mailboxes, §4 (real send through the
  relay: To header, bounce, phone, link). Depends on T014.
  Verify: results recorded; any step not run is reported as not run.

## Dependencies

- T001 is needed only to run tests (T014 and every "tests pass" check).
- US1 (T003-T008) → US2 (T009-T010, same sender method). US3 (T011-T012) is independent of both.
- Polish after all stories.

## Parallel opportunities

- T003 and T004; US3 (T011, T012) alongside US1/US2; T013 alongside T014.
- T005, T006 and T010 edit the same file: run in sequence.

## Implementation strategy

MVP is US1 (readable email). Then US2 (one shared message), then US3 (form). All three ship in one release, so the
upgrade is run once.
