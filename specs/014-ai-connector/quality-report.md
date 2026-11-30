# Quality Report: 014-ai-connector

Scope: full, then integration (delta) · Base: `f7dcd4b` (feature files untracked: `serichai_ai_connector/`, `specs/014-ai-connector/`, plus `/home/odoo/serichai-odoo/CLAUDE.md`).

## Verdict: PASS

The gate passes (60 tests: 45 TCs, 1 extra and 14 review regression tests). Every P1 scenario has a passing test that asserts its "Then". There are no contract violations and no security issues. All 5 earlier minor findings (QE1-QE5) and the 9 code-review findings (CR1-CR9) are fixed, and each fix has a regression test. No findings remain open.

## Acceptance criteria

| ID | Status | Evidence |
|----|--------|----------|
| US1.AS1 / FR-001 / FR-002 | met | `test_tc001_create_both_kinds`, `test_tc002_address_prefilled`, `test_review_cr1_kind_switch_updates_default_url`; `models/ai_connection.py:82-86` |
| US1.AS2 / FR-004 | met | `test_tc009_test_connection_ok`; `ai_connection.py:88-101` |
| US1.AS3 / FR-004 / FR-011 | met | `test_tc010_test_connection_wrong_key`, `test_tc050_refused_key` |
| US1.AS4 / FR-003 | met | `test_tc003_non_admin_denied`, `test_tc004_arch_per_role`, `test_tc011_non_admin_cannot_test` |
| US1.AS5 / FR-015 | met (server side) | `test_tc005..tc008`; `views/res_config_settings_views.xml`. The masked widget in the browser is not tested in code (test-design §7). Quickstart walkthrough not run |
| US2.AS1 / FR-005 | met | `test_tc020_no_tools`, `test_tc030`, `test_tc031`, `test_tc040`, `test_tc041`, `test_review_cr3_system_prompt_first` |
| US2.AS2 / FR-007 / FR-008 | met | `test_tc021_tool_on_record`, `test_tc032_replay`, `test_tc042_replay_with_thinking`, `test_tc061`, `test_review_cr6_empty_tool_arguments`, `test_review_cr2_get_date_user_timezone` |
| US2.AS3 / FR-006 | met | `test_tc022_history_untouched`, `test_review_cr3_system_prompt_first` (history snapshot unchanged); `ai_connection.py:131,149` |
| US2.AS4 / FR-007 / FR-008 | met | `test_tc023_unknown_tool`, `test_tc024_failing_tool_rolled_back`, `test_review_cr7_concurrency_error_reraised` |
| US2.AS5 / FR-008 / NFR-002 | met | `test_tc025_user_rights_sudo_dropped`; `ai_connection.py:146-147` |
| US2.AS6 / FR-009 / NFR-004 | met | `test_tc026_endless_tool_calls`, `test_review_qe4_max_iterations_clamped`; `ai_connection.py:152-154` |
| US3.AS1 / FR-011 | met | `test_tc050_refused_key` |
| US3.AS2 / FR-012 | met | `test_tc051_busy_then_ok`, `test_tc057_retry_wait_bounds` |
| US3.AS3 / FR-012 | met | `test_tc052_busy_twice` |
| US3.AS4 / FR-013 | met | `test_tc053_timeout`, `test_review_cr4_other_request_errors` |
| US3.AS5 / NFR-001 / SC-005 | met | `test_tc054_key_never_leaks`, `test_tc007_key_write_only`, `test_review_qe2_scrub_before_truncate`, `test_review_qe5_redirect_refused` |
| EC-1 / FR-014 | met | Claude: `test_tc043_refusal`; OpenAI-compatible: `test_review_qe1_refusal`; `clients/openai_compat.py:46` |
| EC-2 | met | `test_tc024`, `test_tc042` |
| EC-3 / FR-010 | met | `test_tc033_schema_fix`; `clients/base.py:80-99` |
| EC-4 | met | `test_tc012_missing_setting` |
| EC-5 / FR-014 | met | `test_tc055_unexpected_answer`, `test_tc035`, `test_review_cr8_qe3_malformed_answers`, `test_review_cr5_null_usage` (both clients) |
| EC-6 | met | `test_tc013_self_hosted_without_key` |
| api#attachments / #unreachable / #rejected | met | `test_tc036`, `test_tc056`, `test_rejected_not_retried` |
| admin#clear | met | `test_tc014_clear_api_key` |
| api#aitool / R1 excludes | met | `test_tc060`..`test_tc064` |
| Claude history replay | met | `test_review_cr9_empty_assistant_history`; `clients/anthropic.py:85-98` |
| NFR-005 (Thai) | met | `i18n/th.po`: 53 msgids (the new "redirect" message included), none left empty; `.pot` regenerated |
| SC-001, real-provider compatibility | not verified | Quickstart §3.2-3.5 and §4 not run: they need real keys (engineer and reviewer) |

TC traceability: all 45 TCs (TC-001..014, 020..026, 030..036, 040..043, 050..057, 060..064) still have exactly one `test_tcNNN_*` method each. None is skipped, and each still asserts its "Then". The fakes stay inside the test-design §2 limits: HTTP at `requests.Session.send`, `time.sleep`, `freezegun` (tools layer, CR2), and the one `ai.tool` method patched in the loop layer (CR7 makes it raise a psycopg2 error). Minor deviation with a reason: TC-021 uses an internal user with `base.group_partner_manager`, because posting on a partner needs write access.

## Gates

- `cd odoo && ../.venv/bin/python3 odoo-bin --addons-path=addons,../muk_web_theme,../serichai-odoo -d serichai-test-012 -u serichai_ai_connector --test-enable --test-tags /serichai_ai_connector --stop-after-init` → pass (0 failed, 0 errors of 60 tests, 72 with subtests; re-run by the reviewer after the delta). The only warning is the environment's `http_interface` config warning.
- Each task's `Verify:` (tests fail first) → I accepted the engineer's report (14 `test_review_*` tests failed before the fixes: 25 failures and 12 errors including subtests). I can't re-check it after the fact.
- Earlier `odoo-bin shell` check (full review, rolled back) → a non-system ERP manager cannot create `res.config.settings` (ACL). This delta did not affect it.

## Conformance

- Contracts: field groups, buttons, settings block id/xpath, `_run` signature and return value, error messages and the message shape all match `contracts/*.md`. The new "redirect" message is an extra error case. design.md §6 documents it together with the other review changes.
- design.md §6 deviations (`_post(url, ...)`, `_tool_schema(tool)` plus `_fix_schema`, invalidation in the inverse, hostname check, 501 → "rejected", `max_tokens` visible for Claude, and the review fixes CR3/QE4/CR9/QE5/CR7) are documented and acceptable.
- Constitution: ACL present. Both `sudo()` uses carry a comment. The broad `except Exception` in `_process_tool_call` is justified in the plan's Complexity Tracking, and `psycopg2.OperationalError` now passes through ahead of it (`ai_connection.py:198-201`). No SQL. `action_*` call `ensure_one()`. The scope stays surgical: no edits under `odoo/`, `muk_web_theme/` or `ai/`.

## Delta review (integration, after QE1-QE5 and CR1-CR9)

Each fix was checked against the code and its regression test.

| Fix | Code | Regression test | Result |
|-----|------|-----------------|--------|
| CR1 kind switch replaces a default URL, keeps a custom one | `ai_connection.py:82-86` | `test_review_cr1_kind_switch_updates_default_url` | ok |
| CR2 get_date uses the user's date | `ai_tool.py:59-61` (`context_today`) | `test_review_cr2_get_date_user_timezone` (Asia/Bangkok, frozen at 20:00 UTC → next day) | ok |
| CR3 system prompt at index 0 | `ai_connection.py:132-134` | `test_review_cr3_system_prompt_first` (order + caller list unchanged) | ok |
| CR4 other `RequestException` → "could not be reached" | `clients/base.py:142-150` | `test_review_cr4_other_request_errors` (key scrubbed in the log, no retry) | ok |
| CR5 null token counts → 0 | `openai_compat.py:47-52`, `anthropic.py:112-117`, `ai_connection.py:163-164` | `test_review_cr5_null_usage` (both clients) | ok |
| CR6 empty/null tool arguments → `{}` | `openai_compat.py:89-99` | `test_review_cr6_empty_tool_arguments` (`""`, `"null"`, `None`); TC-035 still covers a raw unparsable string | ok |
| CR7 psycopg2 `OperationalError` re-raised | `ai_connection.py:198-201` | `test_review_cr7_concurrency_error_reraised` (SerializationFailure, LockNotAvailable) | ok |
| CR8/QE3 malformed message/usage → "unexpected answer" | `openai_compat.py:35-54`, `anthropic.py:19-22,101-117` | `test_review_cr8_qe3_malformed_answers` (5 shapes) | ok |
| CR9 empty assistant message → "(no answer)" block | `anthropic.py:85-98` | `test_review_cr9_empty_assistant_history` | ok. The placeholder is wire text for the model and never shown to users, so it needs no translation |
| QE1 OpenAI refusal text returned | `openai_compat.py:45-46` | `test_review_qe1_refusal` | ok |
| QE2 scrub before truncate | `base.py:183,214-215` | `test_review_qe2_scrub_before_truncate` (key straddling the 500/200 cut, message and log) | ok |
| QE4 `max_iterations` clamped to 10 | `ai_connection.py:152-154` | `test_review_qe4_max_iterations_clamped` (20 → 10, 1 kept) | ok |
| QE5 no redirects, own message | `base.py:117-123,152-162` | `test_review_qe5_redirect_refused` (301/302/307/308, `allow_redirects is False`, no retry) | ok |

The key never leaks. Every log line and message built from provider text, or from a `requests` error, goes through `_scrub` before any cut. The redirect message and its log line carry only the status code, not the `Location` value.

## Findings

### Critical
None.

### Major
None.

### Minor
None open. QE1-QE5 from the full review are resolved (see Delta review).
