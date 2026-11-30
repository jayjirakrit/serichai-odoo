# Contract: `ai.connection` / `ai.tool` Python API (area `backend`, in-process)

Defined by `serichai-odoo/serichai_ai_connector/`, which copies OCA `ai_connection` / `ai_tool` (commit
`aaa33af`) and keeps their public names and shapes, so OCA-style tools and callers stay
compatible (only the xmlid prefix and import path change: `serichai_ai_connector.*`). Producer:
`serichai-odoo/serichai_ai_connector/`. Consumers: future calling features in `serichai-odoo/` (none in
this feature) and the module's own `action_test_connection`. Not an RPC endpoint: `_run` is
private (leading underscore) and cannot be called over `call_kw`.

Errors: user-facing problems raise `odoo.exceptions.UserError` with a translated message; access
problems raise `AccessError`. No message ever contains the access key (NFR-001).

## `ai.connection._run(prompt=None, tools=None, record=None, system_prompt=None, messages=None, max_iterations=None, attachments=None)`

Runs one AI request (FR-005). Same signature and return as OCA `ai_connection`.

| Param | Type | Notes |
|-------|------|-------|
| `self` | `ai.connection` singleton | any internal user; caller env = permission context |
| `prompt` | str | appended as a `user` message |
| `system_prompt` | str | appended as a `system` message (Claude: top-level `system`) |
| `tools` | `ai.tool` recordset | only these may be called; rebound to the current user (FR-008) |
| `record` | any recordset | passed to `record`/`generic_model` tools; rebound to the current user |
| `messages` | list[dict] | prior history; **never modified** (FR-006) |
| `max_iterations` | int | default `_max_iterations` = 10 (FR-009) |
| `attachments` | `ir.attachment` | not supported in v1: `UserError` |

**Returns** `(content: str, prompt_tokens: int, completion_tokens: int, iterations: int)`.

**Guarantees**
- Every `tool_call` of a round gets exactly one `tool` reply in order, also for unknown tools
  (`{"error": "Unknown tool <name>", "type": "UnknownTool", "tool": name}`) and failures
  (`{"error": str(e), "type": ExcClass, "tool": name}`) (FR-007).
- Each tool runs in its own savepoint as `self.env.user` without superuser; a failing tool
  leaves no change, earlier successful tools of the same round keep theirs (FR-008, EC-2).
- At most `max_iterations` provider rounds, each with at most one retry (NFR-004).

**Errors**

| Case | Exception | Message (en, Thai in `i18n/th.po`) |
|------|-----------|-----------------------------------|
| `#rounds` | `UserError` | "The AI request did not finish within %(max)s rounds." |
| `#missing-setting` | `UserError` | "AI connection %(name)s has no %(setting)s." (address / model / access key) |
| `#unauthorised` (401/403) | `UserError` | "The AI connection %(name)s is not authorised. Contact an administrator." |
| `#busy` (429/5xx/529 twice) | `UserError` | "The AI service is busy. Try again later." |
| `#timeout` | `UserError` | "The AI service did not answer within %(seconds)s seconds." |
| `#unreachable` | `UserError` | "The AI service could not be reached." |
| `#rejected` (other 4xx) | `UserError` | "The AI service rejected the request: %(detail)s" (detail scrubbed) |
| `#unexpected` | `UserError` | "The AI service returned an unexpected answer." |
| `#attachments` | `UserError` | "This AI connection does not support attachments." |

A refusal (`stop_reason: "refusal"`) is **not** an error: its text is returned (EC-1).

## Message shape

Neutral dicts (OCA shape plus `anthropic_content`):

```python
{"role": "system" | "user" | "assistant" | "tool",
 "content": str,
 "tool_calls": [{"id": str, "name": str, "arguments": dict | str}],   # assistant only
 "tool_call_id": str,                                                  # tool only
 "anthropic_content": list}   # assistant only, Claude: raw content blocks replayed verbatim
```

## Client: `handle_message(messages, temperature=None, **kwargs) -> dict`

`OpenAICompatClient` and `AnthropicClient` (`serichai_ai_connector/clients/`), built by
`_get_client_openai(tools)` / `_get_client_anthropic(tools)` with `self.sudo()`.

```python
{"message": {"role": "assistant", "content": str, "tool_calls": [...], ...},
 "tool_calls": [{"id": str, "name": str, "arguments": dict | str}],   # empty list = final answer
 "usage": {"prompt_tokens": int, "completion_tokens": int}}
```

- Must not mutate `messages` or its dicts.
- Raises only `UserError` (cases above).

| Provider | Request | Response mapping |
|----------|---------|------------------|
| OpenAI-compatible | `POST {url}/chat/completions`; `Authorization: Bearer` if key; `model`, `messages`, `tools` (function), `max_tokens` + `temperature`, or `max_completion_tokens` only on `api.openai.com` | `choices[0].message.content`; `tool_calls[].function.arguments` JSON-decoded; `usage.prompt_tokens/completion_tokens` |
| Claude | `POST {url}/messages`; `x-api-key`, `anthropic-version: 2026-10-21`; top-level `system`; `max_tokens`; no `temperature`; tools `{name, description, input_schema}`; tool replies → one user message of `tool_result` blocks (`is_error` on failure) | `text` blocks joined (thinking ignored); `tool_use` → `tool_calls`; raw `content` → `anthropic_content`; `input_tokens/output_tokens` → `prompt_tokens/completion_tokens` |

## `@aitool` and `ai.tool` (copied, unchanged contract)

- Declare a tool: `from odoo.addons.serichai_ai_connector.tools import aitool`; decorate a model method
  `@aitool(input_schema={...}, output_schema={...}, required_inputs=[...])`; it must return a
  dict. Register an `ai.tool` record (`name`, `description`, `model_id`, `function_name`, `kind`).
- `ai.tool._get_tool_definition() -> {"name", "description", "inputSchema", "outputSchema"}`.
- `ai.tool._execute_tool(*args, record=None, **kwargs)`: `generic` calls the model method;
  `generic_model` passes `record=`; `record` calls the method on `record`. `ValueError` when a
  required record is missing or of another model.
- Shipped tools: `serichai_ai_connector.current_date` (`get_date`), `serichai_ai_connector.post_message`
  (`post_message`, sanitises the body with `_ai_post_message_parse_body`).

## Extension point

Another addon adds a provider with `kind = fields.Selection(selection_add=[("x", "X")],
ondelete={"x": "cascade"})` and `_get_client_x(self, tools)` returning an `AiConnectionClient`
subclass from `odoo.addons.serichai_ai_connector.clients.base`.

## Consumer usage

- **backend** — calling features (future): read record data as the caller (never `sudo()`),
  call `_run` before any write (no row locks held during HTTP), treat `content` as untrusted text
  (sanitize, e.g. `ai.tool._ai_post_message_parse_body`; never `eval`), and let `UserError`
  propagate to the user.
- **backend** — `serichai_ai_connector/models/ai_connection.py` `action_test_connection()`: calls
  `_run(prompt=..., max_iterations=1)` and turns success into a notification.
