# Research: AI Connector (014)

Phase 0 of `/speckit-plan`. The spec has no NEEDS CLARIFICATION markers; the items below
settle the technical unknowns. Sources: `odoo19_ai_connector_solution_plan.md` (solution plan),
`docs/ai-integration-oca.md`, OCA code in `ai/ai_connection` and `ai/ai_tool` (commit `aaa33af`,
reference only),
Odoo 19 web client source, Claude API reference (claude-api skill, cached 2026-11).

## R1. Copy the needed OCA code instead of extending it (Gate 2 decision)

- **Decision**: new self-contained addon `serichai-odoo/serichai_ai_connector/` (AGPL-3) that **copies**
  from OCA `ai_connection` / `ai_tool` (commit `aaa33af`) only what is needed, with the loop fixes
  written directly into the copied code:
  - `ai.connection` (name, kind, active, url, model, temperature, `_run`, `_run_ai`,
    `_process_tool_call`, `_process_tool_call_result`) — new fields and kinds added in place;
  - `AiConnectionClient` base (`client.py`) → `clients/base.py` (same class name, plus the shared
    HTTP helpers);
  - `ai.tool` (`_get_tool_definition`, `_execute_tool`, `_ai_get_date`, `_ai_post_message`,
    `_ai_post_message_parse_body`) and its two data records (`current_date`, `post_message`);
  - `@aitool` decorator (`tools.py`); ACL rows; `ai.connection` views and one menu.
  Not copied: `ai.tool` views/menu (admins never edit tools; records come from code), OCA demo
  fake model, `ai_oca_bridge`.
- **Depends**: `mail` (chatter for `post_message`), `base_setup` (Settings anchor). Manifest
  `excludes: ["ai_connection", "ai_tool"]` because both define the same models.
- **Compatibility kept**: model names `ai.connection` / `ai.tool`, `_run` signature and return,
  `handle_message` contract, `@aitool` import shape (`from odoo.addons.serichai_ai_connector.tools import
  aitool`), `_get_client_<kind>` extension point, tool kinds `generic` / `generic_model` / `record`.
  Tools written for OCA port by changing the import path and xmlid prefix (`ai_tool.post_message`
  → `serichai_ai_connector.post_message`).
- **Attribution**: copied files keep the `Copyright 2026 Dixmit` + AGPL-3 header; manifest
  `author: "Serichai, Dixmit, Odoo Community Association (OCA)"`, `license: "AGPL-3"`.
- **Rationale** (user, Gate 2): no dependency on a third-party checkout outside `serichai-odoo/`,
  no change to the addons path, gate or run script; the defects are fixed where they live instead
  of by replacing an upstream method.
- **Alternatives**: extend OCA via `_inherit` (previous plan; rejected at Gate 2: needs `../ai`
  on the addons path and replaces `_run_ai` wholesale anyway); write a new framework with new
  model names (rejected: breaks compatibility with OCA-style tools for no gain).
- **Consequence**: OCA `ai_connection`/`ai_tool` must never be installed in the same database
  (same `_name`, different xmlids) — guarded by `excludes`; upstream OCA fixes are not received
  automatically (risk in design.md).
- **Implementation deviation**: `models/ai_tool.py` is not copied fully unchanged. It adds
  `_get_model_name()`, which reads `model_id.model` under a commented `sudo()`, used by
  `_get_tool_definition` and `_execute_tool`: internal users cannot read `ir.model`, and tools
  now run as the current user (FR-008). Covered by TC-021.

## R2. Addons path

Unchanged: `addons,../muk_web_theme,../serichai-odoo`. `ai/` stays as a reference checkout only;
it is not on any addons path, the gate or `tools/run/run_odoo.sh`.

## R3. Loop defects fixed in the copied code (FR-006..009)

OCA `_run` appends to the caller's `messages`; `_run_ai` builds the error reply for a failing tool
but never appends it, skips unknown tools, and allows 50 rounds.

- **Decision**: `_run` builds the request on a copy (`list(messages or [])`); `_run_ai` sends every
  `tool_call` through `_process_tool_call(tools, tool_call, record)`, which always returns a reply
  (unknown tool, exception or result); `_max_iterations = 10`. Signature of
  `_process_tool_call` differs from OCA (takes the tool set, resolves the tool itself); it is
  private, so no caller is affected. The per-kind `_process_tool_call_result_<kind>` hook is
  dropped (no kind needs it: clients translate replies).
- Each tool runs inside `cr.savepoint()`; tools and record are rebound with
  `with_user(self.env.user)`, which also drops a caller's `sudo()` (FR-008, NFR-002).
- Error reply content: `{"error", "type", "tool"}`.
- `json.dumps(..., default=str)` so tool results containing dates do not crash the loop.
- `attachments` stays in the `_run` signature for compatibility but raises `UserError` (no
  provider client supports files in v1; OCA's base64-decoding into `content` is not copied).
- **Broad `except Exception`** around the tool call: any tool failure must reach the AI (FR-007);
  the savepoint has already rolled back its writes. Justified in plan.md Complexity Tracking.

## R4. Neutral message shape and provider replay

- **Decision**: history uses OCA's neutral shape. The assistant message keeps `tool_calls`
  (neutral `{"id","name","arguments": dict}`) because `_run_ai` appends only `message`. Each client
  translates neutral → wire on every request, so the history never holds provider-specific
  shapes, with one exception (R5).
- OpenAI replay: neutral `tool_calls` → `[{"id","type":"function","function":{"name","arguments":
  json string}}]`; `tool` messages → `{"role":"tool","tool_call_id","content"}`.
- Unparsable OpenAI tool arguments are passed on as the raw string; `**arguments` then raises
  `TypeError` inside the try, so the AI receives an error reply (EC-5 for tools).

## R5. Claude specifics (verified against current API reference)

| Topic | Finding | Decision |
|-------|---------|----------|
| API version | Current is `2026-10-21`; it returns 400 for `temperature`/`top_p`/`top_k` on every model | Send `anthropic-version: 2026-10-21`; never send sampling params (spec assumption) |
| Thinking | Current models (e.g. `claude-opus-5-5`) always think; responses carry `thinking` blocks (empty text by default) that **must be passed back unchanged** on the next request of a tool loop | Answer text ignores `thinking`; the assistant message stores the raw `content` blocks under `anthropic_content` and the client replays them verbatim. Deviation from the solution plan's "thinking skipped" |
| Tool results | All `tool_result` blocks of one round go in **one** user message; failures use `is_error: true` | Merge consecutive `tool` messages; `is_error` when the reply has `error` |
| Refusal | HTTP 200, `stop_reason: "refusal"` | Return joined text; if empty, a translated "The AI declined to answer." (EC-1) |
| `max_tokens` | Required; ~16000 is the non-streaming recommendation | Field default 16000 (FR-002) |
| Errors | 401/403 auth, 429 (`retry-after`), 500, 529 overloaded | R7 mapping |
| Server-side fallbacks | Beta param recommended for some models | Not sent: connector is model-agnostic and FR-014 wants the refusal returned |

## R6. OpenAI-compatible specifics

- `POST {url}/chat/completions`, `Authorization: Bearer <key>` only when a key is set (EC-6).
- Official OpenAI host (`api.openai.com`): send `max_completion_tokens` and omit `temperature`
  (current reasoning models reject `max_tokens` and non-default temperature). Other hosts
  (DeepSeek, Qwen DashScope, Ollama, vLLM): `max_tokens` + `temperature`. Accepted at Gate 2.
- The kind onchange prefills only the service address, never a model (Gate 2).

## R7. HTTP and error mapping (FR-011..014, NFR-001, NFR-004)

- `requests.post(url, json=..., headers=..., timeout=connection.timeout)`; no new pip dependency.
- 401/403 → `UserError` "not authorised, contact an administrator", no retry.
- 429, 500, 502, 503, 504, 529 → one retry after `retry-after` seconds (default 1 s, capped at
  the connection timeout so the user never waits more than two rounds), then "busy, try later".
- Other 4xx → "AI service rejected the request: <provider message>" (useful for wrong model).
- `requests.Timeout` → "did not answer within N seconds"; no retry.
- `requests.ConnectionError` (incl. Odoo's test `BlockedRequest`) → "could not reach".
- Non-JSON or missing keys on 200 → "unexpected answer" (EC-5).
- Every provider text shown or logged goes through `_scrub()` (replaces the key with `***`);
  headers are never logged.

## R8. JSON-Schema fix for tool definitions (FR-010, EC-3)

`@aitool` lets authors write `{"type": "date"}` (the copied `get_date` output schema; kept
as-is for OCA compatibility). `_tool_schema()` walks
`properties`/`items` recursively: `date`/`datetime` → `{"type":"string","format":"date[-time]"}`,
other unknown types → `string`. Output: OpenAI `{"type":"function","function":{name, description,
parameters}}`; Claude `{name, description, input_schema}`.

## R9. Access key handling (FR-003, FR-015, NFR-001)

- **Decision**: fields defined directly on the copied `ai.connection`. Stored `api_key` (`groups="base.group_system"`) is never put in a view. Views use
  `api_key_input` (non-stored compute returning `False`, inverse writes `api_key` when non-empty,
  `password="True"`), plus `api_key_set` (Boolean, "Key saved") and `action_clear_api_key`.
  Same pattern as `res.users.password` (compute + inverse).
- **Rationale**: the spec's "replaceable but never displayed again in readable form" is met
  literally: the key never leaves the server after save, not even masked in the DOM.
- **Alternative**: `password` widget directly on `api_key` (solution plan) — rejected: the value
  is still sent to the browser.
- Clients read `url`, `model`, `api_key`, `timeout`, `max_tokens` from `self.sudo()` inside
  `_get_client_*` only (non-admin callers may use connections, FR-003).
- ACL copied from OCA: `ai.connection` read for `base.group_user`, read/write/create for
  `base.group_system`, no unlink; `ai.tool` read for `base.group_user` only.

## R10. Settings page section (FR-015, US1.AS5)

Options considered (native only, no JS):

| Option | Verdict |
|--------|---------|
| Button "Manage connections" opening the list action | Rejected: spec assumption asks the section to list connections |
| One2many | Impossible: no inverse field from `ai.connection` to a transient model |
| Computed many2many without inverse | Readonly in the UI |
| **Plain `Many2many('ai.connection')` on `res.config.settings`, default = all connections, `groups="base.group_system"`** | **Chosen** |

Why it works natively (Odoo 19 `relational_utils.js`): for a many2many list, clicking a row opens
the `ai.connection` form in a dialog and its **Save writes the connection record directly**
(`record.save()` then `linkTo`); "Add a line" opens the select dialog whose **New** button creates
a connection the same way. Settings **Save** only stores the transient relation rows. The list
uses `delete="0"` (the copied ACL gives admins no unlink anyway). Section placed after the General Settings
"Integrations" block (`base_setup.res_config_settings_view_form`, `//block[@name='integration']`),
`groups="base.group_system"` on block and field (arch stripped and field refused for others;
`res.config.settings` ACL is already system-only). Setting gets `class="col-lg-12"` for full width.

## R11. Test strategy and HTTP mocking

Odoo 19 tests patch `requests.Session.send` to raise `BlockedRequest` for external URLs. Tests
patch `requests.Session.send` with a fake that records each `PreparedRequest` and returns queued
`requests.Response` objects or raises queued exceptions; this exercises the real `requests.post`
path including `timeout`. `time.sleep` in `clients.base` is patched. OCA's `ai_tool` tests are
adapted for the copied `ai.tool` (definition, generic/generic_model/record dispatch, post_message);
OCA's `ai_connection` demo-model tests are not copied (their registry hack is replaced by real
kinds behind the HTTP fake). Details in test-design.md.
