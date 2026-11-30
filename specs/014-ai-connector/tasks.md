---
description: "Task list for 014-ai-connector"
---

# Tasks: AI Connector

**Input**: `specs/014-ai-connector/` — spec.md, plan.md, design.md, test-design.md, data-model.md,
contracts/ai-connection-api.md, contracts/ai-connection-admin.md, research.md, quickstart.md

**Tests**: Mandatory. One test task per test file in test-design.md §4, written first and failing
before the implementation that makes it pass.

**Area**: every path below is in area `backend` (`serichai-odoo/`). No `frontend` task (no
`static/` files). Paths are relative to the repo root `/home/odoo/serichai-odoo/`.

**Gate** (`<file>` filter optional):
`cd odoo && ../.venv/bin/python3 odoo-bin --addons-path=addons,../muk_web_theme,../serichai-odoo -d serichai-test-012 -u serichai_ai_connector --test-enable --test-tags /serichai_ai_connector --stop-after-init`
(first run: `-i serichai_ai_connector` instead of `-u`).

**Copy source** (read-only reference, never loaded or edited): `ai/ai_connection/`,
`ai/ai_tool/` at OCA commit `aaa33af`. Copied files keep the Dixmit AGPL-3 header.

## Format: `[ID] [P?] [Story] Description`

---

## Phase 1: Setup

- [X] T001 Create the addon skeleton `serichai-odoo/serichai_ai_connector/`: `__init__.py` (imports `models`), `models/__init__.py`, `clients/__init__.py`, `tests/__init__.py`, and `__manifest__.py` exactly per design.md §4.3: `"version": "19.0.1.0.0"`, `"license": "AGPL-3"`, `"author": "Serichai, Dixmit, Odoo Community Association (OCA)"`, `"depends": ["mail", "base_setup"]`, `"excludes": ["ai_connection", "ai_tool"]`, `"external_dependencies": {"python": ["requests"]}`, data list `security/ir.model.access.csv`, `data/ai_tool_data.xml`, `views/ai_connection_views.xml`, `views/res_config_settings_views.xml`.

---

## Phase 2: Foundational (blocks all stories)

- [X] T002 [P] Copy OCA `@aitool` decorator into `serichai-odoo/serichai_ai_connector/tools.py` (verbatim from `ai/ai_tool/tools.py`, header kept).
- [X] T003 [P] Copy OCA `ai.tool` into `serichai-odoo/serichai_ai_connector/models/ai_tool.py` (fields `name` required, `description`, `model_id` Many2one `ir.model` readonly/required/`ondelete="cascade"`, `function_name` readonly/required, `kind` Selection `generic`/`generic_model`/`record` default `record`; methods `_get_tool_definition`, `_execute_tool`, `_ai_get_date`, `_ai_post_message`, `_ai_post_message_parse_body` unchanged; import `..tools.aitool`) and `serichai-odoo/serichai_ai_connector/data/ai_tool_data.xml` (records `current_date` and `post_message`, OCA ids kept, `model_id` ref `model_ai_tool`). Register in `models/__init__.py`. No `ai.tool` views or menu.
- [X] T004 [P] Create `serichai-odoo/serichai_ai_connector/security/ir.model.access.csv` with exactly the 3 rows in data-model.md: `access_ai_connection_user` (`base.group_user`, 1,0,0,0), `access_ai_connection_system` (`base.group_system`, 1,1,1,0), `access_ai_tool_user` (`base.group_user`, 1,0,0,0).
- [X] T005 Create `serichai-odoo/serichai_ai_connector/models/ai_connection.py` with the copied OCA base fields (data-model.md): `name` Char required; `kind` Selection required with values `openai` "OpenAI-compatible", `anthropic` "Claude"; `active` default True; `url` Char "Service Address" `groups="base.group_system"`; `model` Char `groups="base.group_system"`; `temperature` Float default 0.8; class attribute `_max_iterations = 10`. Register in `models/__init__.py`. (Depends on T001.)
- [X] T006 [P] Create `serichai-odoo/serichai_ai_connector/clients/base.py` with the OCA `AiConnectionClient` base (`handle_message` contract, `__init__(connection, tools)` holding the sudo'ed connection) and a minimal `_post(url, headers, payload)` helper: `requests.Session().post(..., json=payload, timeout=connection.timeout)`, returns parsed JSON (error mapping comes in T030).
- [X] T007 [P] Create test helpers `serichai-odoo/serichai_ai_connector/tests/common.py` per test-design.md §6: `AiConnectorCase(TransactionCase)` with `user_admin`, `user_internal`, `user_erp_manager`, `connection_openai` (DeepSeek URL, key `sk-test-openai-123`), `connection_anthropic` (key `sk-ant-test-456`), one archived connection, partner "AI Test"; `mock_http(*items)` context manager patching `requests.Session.send` (queued `Response`s/exceptions, records `url`, `headers`, decoded JSON body, `timeout`; fails on over/under-consumption); payload builders `openai_text`, `openai_tool_calls`, `anthropic_text`, `anthropic_tool_use(thinking=True)`, `http_error(status, body, headers)`.

**Checkpoint**: addon installs (`-i serichai_ai_connector`) with both models, ACL and tool data.

---

## Phase 3: User Story 1 — Configure and test an AI connection (P1) 🎯 MVP

**Goal**: an administrator creates an OpenAI-compatible or Claude connection with address, model and access key (from the connection menu or the Settings "AI Connector" block), and checks it with Test connection; non-admins can't see or change it.

**Independent Test**: test_ai_connection.py passes; quickstart.md §US1 walkthrough.

### Tests for User Story 1

- [X] T008 [US1] Write `serichai-odoo/serichai_ai_connector/tests/test_ai_connection.py` (import in `tests/__init__.py`) covering TC-001, TC-002, TC-003, TC-004, TC-005, TC-006, TC-007, TC-008, TC-009, TC-010, TC-011, TC-012, TC-013, TC-014 per test-design.md §4.1.1; TC-003 follows the reference test in test-design.md §5.1. Verify: tests exist and fail before implementation. (Depends on T007.)

### Implementation for User Story 1

- [X] T009 [US1] Add key and limit fields to `serichai-odoo/serichai_ai_connector/models/ai_connection.py` per data-model.md: `api_key` Char `groups="base.group_system"` (never in a view); `api_key_input` Char non-stored, `groups="base.group_system"`, compute always `False`, inverse sets `api_key` only when non-empty; `api_key_set` Boolean non-stored "Key saved" = `bool(api_key)`, `groups="base.group_system"`; `timeout` Integer default 60; `max_tokens` Integer default 16000; constraint `_check_limits` (`timeout > 0` and `max_tokens > 0`, ValidationError); `_onchange_kind` fills an empty `url` with `https://api.openai.com/v1` / `https://api.anthropic.com/v1`, no model prefill; `_get_client_openai` / `_get_client_anthropic` returning the client with `self.sudo()` (commented). Makes TC-001, TC-002, TC-003, TC-007 pass. (Depends on T008.)
- [X] T010 [P] [US1] Create text-only clients `serichai-odoo/serichai_ai_connector/clients/openai_compat.py` (`POST {url}/chat/completions`, `Authorization: Bearer` only when a key is set, `model`, messages, `max_tokens`+`temperature`, or `max_completion_tokens` and no `temperature` when host is `api.openai.com`) and `serichai-odoo/serichai_ai_connector/clients/anthropic.py` (`POST {url}/messages`, headers `x-api-key`, `anthropic-version: 2026-10-21`, top-level `system`, `max_tokens` always, never `temperature`; text blocks joined, `thinking` ignored in the answer, `input_tokens`/`output_tokens` → `prompt_tokens`/`completion_tokens`). Both check missing `url`/`model` (and key for `anthropic`) and raise `UserError` naming "address"/"model"/"access key" before any HTTP call (EC-4, EC-6). Snippets: design.md §4.1 `clients/openai_compat.py`, `clients/anthropic.py`. (Depends on T006, T009.)
- [X] T011 [US1] Add `action_test_connection()` and `action_clear_api_key()` to `serichai-odoo/serichai_ai_connector/models/ai_connection.py` per design.md §4.1 "admin actions": `ensure_one()`, `check_access("write")` before any HTTP call, `_run(prompt="Reply with the word OK.", max_iterations=1)`, success `display_notification`; clear sets `api_key = False`. Also copy OCA `_run`/`_run_ai` here in their text-only form (no tool handling yet; full loop in T024). Makes TC-009..014 pass. (Depends on T010.)
- [X] T012 [P] [US1] Create `serichai-odoo/serichai_ai_connector/views/ai_connection_views.xml`: copied OCA form/list/search re-ided as `ai_connection_view_form`, `ai_connection_view_list`, `ai_connection_view_search`, `ai_connection_action`, `ai_connection_menu` under `ai_connector_menu_root` "AI" in Settings > Technical; form header button `action_test_connection` (`groups="base.group_system"`); `api_key_input` with `password="True"`, `api_key_set`, "Remove key" button `action_clear_api_key` `invisible="not api_key_set"`; `timeout`, `max_tokens`, `temperature` `invisible="kind == 'anthropic'"`; `url`, `model` admin-only (design.md §4.1). Makes TC-004 pass.
- [X] T013 [P] [US1] Create `serichai-odoo/serichai_ai_connector/models/res_config_settings.py` (`_inherit = "res.config.settings"`, `ai_connection_ids` Many2many `ai.connection`, `groups="base.group_system"`, default all active connections) and register it; create `serichai-odoo/serichai_ai_connector/views/res_config_settings_views.xml` inheriting `base_setup.res_config_settings_view_form`, block `ai_connector` "AI Connector" (`groups="base.group_system"`) after `//block[@name='integration']`, setting `ai_connector_connections` with `<list delete="0">` of `name`, `kind`, `url`, `model`, `api_key_set` (design.md §4.1). Makes TC-005, TC-006, TC-008 pass.
- [X] T014 [US1] Run the gate for `/serichai_ai_connector` and fix until `test_ai_connection.py` passes (14 TCs).

**Checkpoint**: MVP — admins configure and test Claude/OpenAI-compatible connections from Settings.

---

## Phase 4: User Story 2 — Run an AI request with actions on a record (P2)

**Goal**: a calling feature runs `_run(prompt, tools, record, messages)` and gets `(answer, prompt_tokens, completion_tokens, rounds)`; every tool call is answered, tools run as the current user in a savepoint, the caller's history is untouched, max 10 rounds.

**Independent Test**: test_ai_run.py, test_ai_tool.py, test_openai_client.py, test_anthropic_client.py pass.

### Tests for User Story 2

- [X] T015 [P] [US2] Write `serichai-odoo/serichai_ai_connector/tests/test_ai_run.py` covering TC-020, TC-021, TC-022, TC-023, TC-024, TC-025, TC-026 per test-design.md §4.1.2; TC-024 follows the reference test in §5.2. Verify: tests exist and fail before implementation.
- [X] T016 [P] [US2] Write `serichai-odoo/serichai_ai_connector/tests/test_ai_tool.py` covering TC-060, TC-061, TC-062, TC-063, TC-064 per test-design.md §4.1.3; TC-061 follows §5.3. Verify: tests exist and fail before implementation.
- [X] T017 [P] [US2] Write `serichai-odoo/serichai_ai_connector/tests/test_openai_client.py` covering TC-030, TC-031, TC-032, TC-033, TC-034, TC-035, TC-036 per test-design.md §4.1.4. Verify: tests exist and fail before implementation.
- [X] T018 [P] [US2] Write `serichai-odoo/serichai_ai_connector/tests/test_anthropic_client.py` covering TC-040, TC-041, TC-042, TC-043 per test-design.md §4.1.4. Verify: tests exist and fail before implementation.

### Implementation for User Story 2

- [X] T019 [US2] Replace the text-only `_run`/`_run_ai` in `serichai-odoo/serichai_ai_connector/models/ai_connection.py` with the fixed loop (design.md §4.1 "loop" and "one tool call"): `_run` raises `UserError` for `attachments`, builds `history = list(messages or [])` + system/user without touching the caller's list; `_run_ai` rebinds `tools` and `record` with `with_user(self.env.user)`, loops up to `max_iterations or self._max_iterations`, sums usage, returns `(content, prompt_tokens, completion_tokens, iterations)`; `_process_tool_call(tools, tool_call, record)` always returns a `{"role": "tool", "tool_call_id", "name", "content"}` reply: unknown tool → `"type": "UnknownTool"`, any exception inside `self.env.cr.savepoint()` → `{"error", "type", "tool"}` (the one allowed broad `except Exception`, see plan Complexity Tracking); replies `json.dumps(default=str)`; after the last round `UserError` "did not finish within 10 rounds". Makes TC-020..026 pass. (Depends on T015.)
- [X] T020 [P] [US2] Add `_tool_schema(tool)` to `serichai-odoo/serichai_ai_connector/clients/base.py`: converts `ai.tool._get_tool_definition()` and recursively fixes invalid JSON-Schema types in `properties`/`items` (`"date"` → `{"type": "string", "format": "date"}`, unknown → `"string"`, valid types unchanged). Makes TC-033 pass. (Depends on T017.)
- [X] T021 [US2] Add tool support to `serichai-odoo/serichai_ai_connector/clients/openai_compat.py`: `function` tools from `_tool_schema`; parse `arguments` JSON strings into dicts (bad JSON → the loop reply `TypeError`, TC-035); return `tool_calls` both top-level and inside `message`; replay assistant `tool_calls` as `function` calls with JSON-string args and `tool` messages with `tool_call_id`. Makes TC-030..035 pass. (Depends on T020.)
- [X] T022 [US2] Add tool support to `serichai-odoo/serichai_ai_connector/clients/anthropic.py`: tools with `input_schema`; `tool_use` → `tool_calls`; store raw content blocks in `message["anthropic_content"]` and replay them verbatim (incl. `thinking` with signature); group all `tool` replies of a round into one `user` message of `tool_result` blocks with `is_error: true` on failures; `stop_reason == "refusal"` returns the text (empty → "The AI declined to answer."). Makes TC-040..043 pass. (Depends on T020.)
- [X] T023 [US2] Run the gate for `/serichai_ai_connector` and fix until test_ai_run.py, test_ai_tool.py, test_openai_client.py and test_anthropic_client.py pass (23 TCs) and test_ai_connection.py still passes.

**Checkpoint**: tool-calling runs work end to end with mocked providers.

---

## Phase 5: User Story 3 — Clear and safe handling of provider problems (P3)

**Goal**: refused key, busy provider (one retry), timeout, unreachable and unreadable replies give plain messages; the key never appears in a message or log.

**Independent Test**: test_provider_errors.py passes for both kinds.

### Tests for User Story 3

- [X] T024 [US3] Write `serichai-odoo/serichai_ai_connector/tests/test_provider_errors.py` covering TC-050, TC-051, TC-052, TC-053, TC-054, TC-055, TC-056, TC-057 per test-design.md §4.1.4, each for both kinds via `subTest`; TC-051 follows §5.4. Verify: tests exist and fail before implementation.

### Implementation for User Story 3

- [X] T025 [US3] Extend `_post` in `serichai-odoo/serichai_ai_connector/clients/base.py` per design.md §4.1 `clients/base.py`: 401/403 → `UserError` "not authorised ... administrator", no retry; `RETRY_STATUS = {429, 500, 502, 503, 504, 529}` → `time.sleep(retry-after or 1, capped at timeout)` then exactly one retry, then `UserError` "busy, try later"; `requests.Timeout` → "did not answer within %(timeout)s seconds"; `requests.ConnectionError` → "could not be reached"; other 4xx → plain "rejected" message; non-JSON or missing `choices`/`content` → "unexpected answer"; `_scrub(text)` replaces the key with `***` in every message and log line (logger `odoo.addons.serichai_ai_connector`). Makes TC-050..057 pass. (Depends on T024.)
- [X] T026 [US3] Run the gate for `/serichai_ai_connector` and fix until all 45 TCs pass.

---

## Phase 6: Polish & Cross-Cutting

- [X] T027 [P] Generate `serichai-odoo/serichai_ai_connector/i18n/serichai_ai_connector.pot` and add Thai translations of all new labels and messages in `serichai-odoo/serichai_ai_connector/i18n/th.po` (NFR-005).
- [X] T028 [P] Add a `serichai_ai_connector` section to `CLAUDE.md` (copied OCA code, same model names, `excludes` OCA modules, kinds, write-only key, Settings block, loop fixes, test command); no addons-path change.
- [X] T029 Run the full gate once more and the manual checks in `serichai-odoo/specs/014-ai-connector/quickstart.md` (real Claude/OpenAI key, Test connection, `_run` from `odoo-bin shell`, non-admin view).

---

## Dependencies & Execution Order

- Setup (T001) → Foundational (T002–T007) → US1 (T008–T014) → US2 (T015–T023) → US3 (T024–T026) → Polish (T027–T029).
- US1 is needed by US2/US3: the clients and `_run` from T010/T011 are extended there. US2 and US3 touch different code (loop/tools vs. `_post`), but share `clients/base.py`: do T020 and T025 sequentially.
- Within each story: test task first and failing, then implementation, then gate.

## Parallel Opportunities

- Foundational: T002, T003, T004, T006, T007 in parallel (different files).
- US1: T012 and T013 in parallel with T010 after T009.
- US2: all four test tasks T015–T018 in parallel; T021 and T022 in parallel after T020.
- Polish: T027 and T028 in parallel.

## Implementation Strategy

MVP = Phases 1–3 (US1): connections configured and tested from Settings. Then US2 (tool loop), then US3 (error handling), each closed by a green gate.

## Notes

- `ai/` is a read-only copy source; nothing under `ai/`, `odoo/` or `muk_web_theme/` is edited.
- No commits in this file's scope; commit tags per `.sdd.config.json` (`[ADD] serichai_ai_connector: ...`).
