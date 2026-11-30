# Data Model: AI Connector (014)

Two models are defined by `serichai_ai_connector` itself, copied from OCA `ai_connection` / `ai_tool`
(commit `aaa33af`, research R1) with the same `_name`; one existing model is extended. No new
group or record rule.

ACL (`serichai_ai_connector/security/ir.model.access.csv`, copied from OCA):

| id | model | group | r | w | c | u |
|----|-------|-------|---|---|---|---|
| `access_ai_connection_user` | `ai.connection` | `base.group_user` | 1 | 0 | 0 | 0 |
| `access_ai_connection_system` | `ai.connection` | `base.group_system` | 1 | 1 | 1 | 0 |
| `access_ai_tool_user` | `ai.tool` | `base.group_user` | 1 | 0 | 0 | 0 |

## `ai.connection` (new in this addon, `models/ai_connection.py`)

| Field | Type | Stored | Default | Groups | Origin / notes |
|-------|------|--------|---------|--------|----------------|
| `name` | Char, required | yes | — | — | OCA |
| `kind` | Selection, required | yes | — | — | OCA field; values `openai` "OpenAI-compatible", `anthropic` "Claude" defined here; other addons may `selection_add` + `_get_client_<kind>` |
| `active` | Boolean | yes | True | — | OCA |
| `url` | Char | yes | — | `base.group_system` | OCA; label "Service Address" |
| `model` | Char | yes | — | `base.group_system` | OCA |
| `temperature` | Float | yes | 0.8 | — | OCA; not sent to Claude nor to `api.openai.com` |
| `api_key` | Char | yes | — | `base.group_system` | new; never placed in a view; read only by clients via `sudo()` (R9) |
| `api_key_input` | Char | no | `False` | `base.group_system` | new; compute always `False`; inverse sets `api_key` when non-empty; `password="True"` |
| `api_key_set` | Boolean | no | — | `base.group_system` | new; "Key saved" = `bool(api_key)` |
| `timeout` | Integer | yes | 60 | — | new; seconds per HTTP call (FR-002, FR-013) |
| `max_tokens` | Integer | yes | 16000 | — | new; answer length limit (FR-002) |

Class attribute: `_max_iterations = 10` (OCA: 50).

Constraint `_check_limits`: `timeout > 0` and `max_tokens > 0` (ValidationError).
Onchange `_onchange_kind`: fills an empty `url` with `https://api.openai.com/v1` (openai) or
`https://api.anthropic.com/v1` (anthropic); no model prefill.

Required at use (checked by clients, not by the model, because self-hosted needs no key): `url`
and `model` always; `api_key` for `anthropic` (EC-4, EC-6).

## `ai.tool` (new in this addon, `models/ai_tool.py`, copied as-is)

| Field | Type | Notes |
|-------|------|-------|
| `name` | Char, required | name shown to the AI |
| `description` | Text | shown to the AI |
| `model_id` | Many2one `ir.model`, readonly, required, cascade | model holding the `@aitool` method |
| `function_name` | Char, readonly, required | method name |
| `kind` | Selection `generic` / `generic_model` / `record`, default `record` | dispatch in `_execute_tool` |

Data (`data/ai_tool_data.xml`, ids kept from OCA): `current_date` (`get_date`, generic),
`post_message` (`post_message`, generic_model).

## `res.config.settings` (inherit, `models/res_config_settings.py`)

| Field | Type | Groups | Notes |
|-------|------|--------|-------|
| `ai_connection_ids` | Many2many `ai.connection` (relation `ai_connection_res_config_settings_rel`) | `base.group_system` | default: all active connections; rows are edited through the connection form dialog, which saves `ai.connection` directly (research R10) |

## Neutral conversation message (in memory, not stored)

Defined in [contracts/ai-connection-api.md](./contracts/ai-connection-api.md#message-shape).
