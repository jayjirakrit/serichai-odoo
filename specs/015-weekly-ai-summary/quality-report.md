# Quality Report: 015 Weekly AI Summary (SCOPE full, delta re-review)

**Verdict: PASS WITH NOTES**

## Acceptance criteria (evidence = test in `tests/test_weekly_summary.py`)

| ID | Result | Evidence |
|----|--------|----------|
| US1.AS1-3, FR-002/008/009/022, SC-001 (P1) | met | test_tc006_ai_answer_in_email |
| US5.AS1, FR-010/020, EC-6, SC-003 (P3/Must) | partial | test_tc007_tool_loop_end_to_end; see finding 1 (confidential sentinel not exercised) |
| US2.AS1/2/4, FR-011/019/021, EC-2/8/9, SC-004 | met | test_tc008_plain_fallback, test_corrupt_connection_param_falls_back |
| US3.AS1, FR-001 | met | test_tc001_default_off |
| US3.AS2, US4.AS3, FR-003/014, EC-1/4, SC-007 | met | test_tc011_recipients, test_recipients_checked_at_send_time (active/share/email re-checked at send) |
| US3.AS3, FR-003 | met | test_tc002_portal_rejected |
| US3.AS5, FR-004 | met | test_tc003_non_admin_blocked |
| US4.AS1, FR-013 | met | test_tc009_no_open_tasks |
| US4.AS2, FR-001, SC-002 | met | test_tc010_not_eligible, test_project_without_stage_is_eligible |
| FR-005/006/018 | met | test_tc004 (total/truncated at 201), test_cap_real_total_in_email_and_prompt |
| FR-016, tool/cron contract | met | test_tc005; cron isolation: test_cron_isolates_unexpected_errors |
| Summary not in project chatter | met | test_summary_not_in_project_chatter |
| FR-012, FR-015, US3.AS4, US5.AS2, NFR-002, SC-005/006 | not in code (per test-design section 7) | connector 014 tests / quickstart |

TC-001..TC-018 (test-design.md) all have a matching test (`test_tc001`..`test_tc018`), all passing; none skipped. FR-023 (TC-012..017) and install (TC-018) covered.

## Gates
- `odoo-bin -u serichai_project_weekly_summary --test-enable --test-tags /serichai_project_weekly_summary` on serichai-test-012 → pass (27 tests, 0 failed, 0 errors; re-run by me after the refactor, the Thai prompt and the Thai email text; needs `--http-port` if 8069 is busy).

## Delta review 2 (merge of methods, Thai prompt, Thai email text)
- `_send_weekly_summary` folded into the cron and `_weekly_summary_projects` inlined: behaviour unchanged (eligibility search, per-project savepoint, ordered by id); tests no longer patch it (earlier minor 2 closed).
- Thai prompt `prompts/email_summary_prompt.md` keeps the `STATUS: <on_track|at_risk|late>` line the parser needs (line 31); English copy `_en.md` is unread. Thai labels in STATUS_LABELS, AI_NOTE, NO_STAGE_LABEL and the template meet FR-009. No new security surface.

## Delta review (earlier findings)
- Earlier minor 3 (cron isolation): fixed. `_cron_send_weekly_summaries` wraps each project in `cr.savepoint()` plus `except Exception` with `_logger.exception`, so one project's failure rolls back only that project. The swallow is logged with the project id (no PII) and is intentional. Proven by test_cron_isolates_unexpected_errors (first project gets no mail, second does).
- Corrupt connection param: `int()` ValueError converted to UserError, falls back to the plain email (test).
- Truncation: tool returns `total`/`truncated`; the template tile shows the real total and a note; the prompt tells the AI. `search_count` runs only when the limit is hit. OK.
- Recipients re-checked at send time (active, not share, has email); an empty set returns before any AI call.
- Mail created with `model: False, res_id: 0`: it is still queued and delivered to `recipient_ids`, and the test shows no `mail.message` on the project chatter. No leak of task content into the chatter; the body goes only to the fixed recipients.

## Findings

### Major
none

### Minor
1. `tests/common.py:_task` + test_tc004/test_tc007 · backend · `confidential_description` is silently dropped when `serichai_project_access` is not installed (it is not installed in serichai-test-012), so the CONF_SENTINEL assertions (FR-010, NFR-001, SC-003) pass vacuously. Production is safe (explicit `TASK_FIELDS` whitelist). Fix: run the gate with `serichai_project_access` installed, or make the test fail loudly when the field is absent.
2. `tests/test_weekly_summary.py` (TC-008 last subtest, ~line 236, and the new test_cron_isolates_unexpected_errors, ~line 263) · backend · patches `_weekly_summary_projects`, which is part of the unit under test (test-design section 2 allows only `_run`/`mock_http`/`file_open`). The new test repeats this deviation. Fixed in the refactor: `_weekly_summary_projects` was inlined into the cron and the tests no longer patch it (projects are searched ordered by id).
3. `models/project_project.py:_ai_get_task_summary` · backend · overdue compares a UTC datetime string `[:10]` against `context_today`, so tasks due in the Bangkok evening or early morning can be flagged a day off. Fix: convert with `fields.Datetime.context_timestamp`.
4. `models/project_project.py:_ai_get_task_summary` · backend · the cron runs as OdooBot, so `task_properties` hidden from some groups by spec 002/009 go to the AI and the email. This matches FR-010 but should be confirmed with the business.
5. `data/mail_template_data.xml` · backend · noupdate, so template edits (including the new truncation row) need a manual reload on installed DBs. Document it in the upgrade notes.
6. `models/project_project.py:_cron_send_weekly_summaries` · backend · `except Exception` also catches a failure after `send_mail` queued the mail only if the savepoint rolls back, which it does. Nothing to fix. This is a note on intent, not a defect.

## Security review
- Admin-only fields (`groups='base.group_system'`), the view page and the settings field. TC-003 proves it.
- Confidential/description: the explicit whitelist is the only path to the AI and the email. `sudo` is used only for reading the config parameter. The tool is `_`-prefixed and `record=self` pins it to one project.
- Escaping: all values go through `t-out`. Status colour comes from a dict keyed by a regex-validated status. AI text is not raw HTML.
- Prompt injection: task text appears only in tool results. Recipients come from the DB and are re-validated at send time.
- The broad `except Exception` logs the traceback (error text and project id only). No secrets or PII found. The chatter exclusion avoids exposing task data to project followers.
- No new dependencies beyond `serichai_ai_connector`, `project` and `mail`.

## Conformance
- Contract (`contracts/weekly-summary-ai-api.md`, updated with `total`/`truncated`): the tool name, kind, model and function match; the output schema in code matches.
- Surgical: no unrequested scope. No deviations from design.md found.
