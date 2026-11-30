# Implementation Plan: AI Connector

**Branch**: `014-ai-connector` | **Date**: 2026-12-01 (revised after Gate 2) | **Spec**: [spec.md](./spec.md)

**Input**: `specs/014-ai-connector/spec.md` (approved, incl. FR-015 amendment); solution plan
`odoo19_ai_connector_solution_plan.md`; background `docs/ai-integration-oca.md`; Gate 2 feedback
("copy code from OCA module, not extend"; no `../ai` on the addons path; OpenAI host switch
accepted; no model prefill). Findings in [research.md](./research.md); review aid in
[design.md](./design.md); tests in [test-design.md](./test-design.md).

## Summary

New self-contained addon `serichai-odoo/serichai_ai_connector/` (AGPL-3, attribution to Dixmit/OCA) that
copies the key parts of OCA `ai_connection` / `ai_tool` (commit `aaa33af`) under the same names:
`ai.connection` (with `_run`/`_run_ai`), `ai.tool` (+ `get_date`, `post_message`), `@aitool`, the
client base, ACL, views and one menu. Into that copy it writes: `kind` values `openai`
(OpenAI-compatible) and `anthropic` (Claude) with `requests`-based clients implementing
`handle_message`; write-only access key, `timeout` (60), `max_tokens` (16000); Test connection;
the loop fixes (caller history untouched, every tool call answered, tools in savepoints as the
current user, 10-round cap); provider errors as plain `UserError`s with one retry and the key
scrubbed; and an "AI Connector" block in General Settings with a native many2many list
(admin only).

## Technical Context

**Language/Version**: Odoo 19.0, Python 3.12, XML views. No JS/OWL/SCSS.

**Primary Dependencies**: `mail`, `base_setup`; `requests` 2.31 (already in `.venv`); optional
`markdown` (as in OCA; absent → `plaintext2html`). Manifest `excludes: ai_connection, ai_tool`.

**Storage**: PostgreSQL; new tables `ai_connection`, `ai_tool`, transient relation
`ai_connection_res_config_settings_rel`. See [data-model.md](./data-model.md).

**Testing**: `TransactionCase` post-install; HTTP faked at `requests.Session.send`; 45 TCs.
Gate (unchanged): `cd odoo && ../.venv/bin/python3 odoo-bin --addons-path=addons,../muk_web_theme,../serichai-odoo -d serichai-test-012 -u serichai_ai_connector --test-enable --test-tags /serichai_ai_connector --stop-after-init`.

**Target Platform**: Odoo server (outbound HTTPS to providers); web client for administration.

**Project Type**: Odoo addon, area `backend` only.

**Performance Goals**: bounded by provider latency: ≤ 10 rounds × (timeout + 1 retry) per request.

**Constraints**: no new pip package; key never leaves the server after save; no edits to `ai/`,
`odoo/`, `muk_web_theme/`; synchronous calls (no background jobs); OCA AI modules never installed
alongside.

**Scale/Scope**: 2 new models + 1 inherited, 3 client classes, 1 data file, 2 view files, 1 ACL
file, 1 po file, 7 test files.

## Constitution Check

| Principle / standard | Result |
|----------------------|--------|
| I Extend, never fork | Pass: OCA code is copied into our own addon (AGPL-3, attribution kept), not edited in place; `ai/` stays untouched and is not loaded; `res.config.settings` extended by `_inherit` and view `inherit_id`. |
| II Odoo conventions | Pass: one file per model (`ai_connection.py`, `ai_tool.py`, `res_config_settings.py`), `<model>_views.xml`, `ai_tool_data.xml`, view/action/menu ids per constitution (`ai_connection_view_form`, `ai_connection_action`, `ai_connection_menu`); `action_` methods `ensure_one()`; `self.env._` with named placeholders; `license` declared. Copied OCA code is re-styled to these rules where it differed (record ids, `<record>` attribute order). Module name `serichai_ai_connector` per the solution plan. |
| III Security by default | Pass: ACL for both new models (`ir.model.access.csv`); no record rules needed (connections are global configuration, not user-scoped); `api_key`, `api_key_input`, `api_key_set`, `url`, `model`, `ai_connection_ids` carry `groups="base.group_system"`; actions call `check_access("write")`; `sudo()` only in `_get_client_*`, commented; tools/record forced to `with_user(self.env.user)`; no SQL. |
| IV Test what you change | Pass: 45 TCs incl. positive/negative access (TC-003..006, 011, 014), sudo-drop (TC-025), copied tool behaviour (TC-060..064). |
| V Spec first | Pass: every FR maps to key files (design.md §4) and TCs (test-design.md §3). |
| ORM rules | Deviation: broad `except Exception` in `_process_tool_call` (Complexity Tracking); savepoint isolates it as required. |
| Quality gate | Pass: standard gate command, unchanged. |
| Frontend standards | N/A: no `static/` files. |
| M2M both-sides rule | N/A: `ai_connection_ids` is defined on one side only. |

Re-checked after the Gate 2 revision: unchanged except the removed addons-path deviation.

## Project Structure

### Documentation (this feature)

```text
specs/014-ai-connector/
├── spec.md  plan.md  research.md  data-model.md  quickstart.md  design.md  test-design.md
├── contracts/ai-connection-api.md  contracts/ai-connection-admin.md
├── checklists/requirements.md
└── tasks.md            # /speckit-tasks
```

### Source Code

```text
serichai-odoo/serichai_ai_connector/
├── __init__.py  __manifest__.py        # AGPL-3; author Serichai, Dixmit, OCA; depends mail, base_setup
├── tools.py                            # @aitool (copied)
├── clients/{__init__,base,openai_compat,anthropic}.py   # base = OCA AiConnectionClient + HTTP helpers
├── models/{__init__,ai_connection,ai_tool,res_config_settings}.py
├── data/ai_tool_data.xml               # current_date, post_message (copied)
├── security/ir.model.access.csv
├── views/{ai_connection_views,res_config_settings_views}.xml
├── i18n/{serichai_ai_connector.pot,th.po}
└── tests/{__init__,common,test_ai_connection,test_ai_run,test_ai_tool,
           test_openai_client,test_anthropic_client,test_provider_errors}.py
CLAUDE.md                               # document serichai_ai_connector (no addons-path change)
```

**Structure Decision**: one addon in area `backend`; no frontend files; `ai/` is a reference
checkout only.

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| `except Exception` around tool execution | FR-007: every tool failure (any exception type from any tool) must be answered to the AI or the provider rejects the next request; the savepoint has rolled back the tool's writes | Catching specific exceptions leaves unknown tool errors unanswered and aborts the whole request |

## API Contracts

- [contracts/ai-connection-api.md](./contracts/ai-connection-api.md) — `ai.connection._run`,
  `handle_message`, `@aitool` / `ai.tool` Python API (OCA-compatible), message shape, errors,
  provider extension point; producer `backend` (`serichai_ai_connector`), consumers: future `backend`
  calling features, `action_test_connection`.
- [contracts/ai-connection-admin.md](./contracts/ai-connection-admin.md) — fields, buttons and
  settings field the web client calls over RPC; producer `backend`, consumer: native views
  (web client); no `frontend`-area code.

## Design Sketches

Key implementation snippets for review live in [design.md](./design.md).

## Test Design

Test cases, fixtures and coverage mapped to acceptance criteria live in
[test-design.md](./test-design.md).
