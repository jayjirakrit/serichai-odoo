# Contract: AI connection administration (web client ↔ server, area `backend`)

Native Odoo views only; the frontend area (`**/static/**`) is not touched. This documents the
fields and methods the web client calls over RPC (`web_read`, `web_save`, `call_button`), which
are the public API once the views use them. Producer: `serichai-odoo/serichai_ai_connector/`.

Errors: `AccessError` / `ValidationError` / `UserError` shown by the standard error dialog.

## `ai.connection` fields used by views

| Field | Read | Write | Groups |
|-------|------|-------|--------|
| `name`, `kind`, `active`, `temperature` | internal users | admins | — |
| `url`, `model` | admins | admins | `base.group_system` |
| `api_key_input` | admins (always `False`) | admins (non-empty replaces key) | `base.group_system` |
| `api_key_set` | admins | — | `base.group_system` |
| `timeout`, `max_tokens` | internal users | admins | — |
| `api_key` | never in a view | via `api_key_input` only | `base.group_system` |

Non-admins: fields with `groups` are stripped from arch and `fields_get`; reading them raises
`AccessError`; any write/create raises `AccessError` (ACL, data-model.md) (FR-003, US1.AS4).

## Buttons (`type="object"`, `groups="base.group_system"`)

### `ai.connection.action_test_connection()`
FR-004. `ensure_one()`; `check_access('write')` (non-admin → `AccessError`, no HTTP call);
`_run(prompt="Reply with the word OK.", max_iterations=1)`.
- **200**: `{"type": "ir.actions.client", "tag": "display_notification", "params": {"type":
  "success", "message": "Connection to %(model)s works."}}`
- **Errors**: any `UserError` of [ai-connection-api.md](./ai-connection-api.md#errors) propagates.

### `ai.connection.action_clear_api_key()`
`ensure_one()`; `check_access('write')`; sets `api_key = False` (EC-6, switching to self-hosted).

## `res.config.settings.ai_connection_ids`

FR-015, US1.AS5. Many2many `ai.connection`, `groups="base.group_system"`, default all active
connections. In `base_setup.res_config_settings_view_form`, block `id="ai_connector"` "AI
Connector" after `//block[@name='integration']`, `groups="base.group_system"`.

| Client action | RPC | Effect |
|---------------|-----|--------|
| Open Settings | `onchange`/`web_read` on `res.config.settings` | list shows `name`, `kind`, `url`, `model`, `api_key_set` |
| Click a row, edit, Save in dialog | `web_save` on `ai.connection` | connection written immediately (ACL: admin) |
| Add a line → New → Save | `web_save` (create) on `ai.connection`, then link | connection created |
| Settings Save | `web_save` + `execute` on `res.config.settings` | stores transient relation only; no connection deleted |

Non-admins: block and field absent from arch; `ai_connection_ids` absent from `fields_get`.

## Consumer usage

- **backend** — `serichai_ai_connector/views/ai_connection_views.xml`: form `ai_connection_view_form`
  (name, kind, URL, model, `api_key_input` with `password="True"`, `api_key_set`, `timeout`,
  `max_tokens`, `temperature`, header buttons), list, search, action `ai_connection_action`, menu
  Settings > Technical > AI > AI Connections (`ai_connection_menu`, admins only).
- **backend** — `serichai_ai_connector/views/res_config_settings_views.xml`: settings block with the
  embedded list (`delete="0"`); row dialog uses the same form view.
