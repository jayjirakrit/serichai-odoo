# Design: AI Connector

Spec · Plan · `contracts/*.md` · `test-design.md`. Paths are under `serichai-odoo/serichai_ai_connector/`.

## 1. Approach

Self-contained AGPL-3 addon `serichai_ai_connector` (depends `mail`, `base_setup`) that **copies** the
needed parts of OCA `ai_connection`/`ai_tool` (`ai.connection`, `ai.tool`, `@aitool`, client base,
2 tools, ACL; same names and contracts) and writes the fixes into the copy: two `kind` values
(OpenAI-compatible, Claude) with one HTTP client each, write-only key, timeout, answer limit, Test
connection, a fixed `_run`/`_run_ai`, and an "AI Connector" Settings block (native many2many
list). No JS, no new dependency; `ai/` (reference only), core and MuK untouched.

## 2. Key decisions

| Decision | Choice | Why / trade-off |
|----------|--------|-----------------|
| Base | Copy OCA code (key parts), keep names/contracts; `excludes` OCA modules | Gate 2: no `../ai` dependency; OCA-style tools stay compatible (R1) |
| Loop fix | Written into the copied `_run`/`_run_ai`/`_process_tool_call` | Fix where the defect lives (R3) |
| Tool identity | `with_user(self.env.user)` on tools and record | Drops a caller's `sudo()`; actions use the user's rights (FR-008) |
| History | Neutral shape; clients translate per request; Claude raw blocks kept in `anthropic_content` | Current Claude models return `thinking` blocks that must be replayed unchanged (R5) |
| Claude version | `anthropic-version: 2026-10-21`, never `temperature` | Current version; sampling params 400 there (R5) |
| Key | Stored `api_key` never in a view; write-only `api_key_input` + `api_key_set` | Key never reaches the browser again (R9) |
| Settings | Plain many2many on `res.config.settings`, row dialog saves the connection directly | Native list, no JS, no inverse needed (R10) |
| Retry | One retry on 429/5xx/529 after `retry-after` (default 1 s, capped at timeout) | FR-012, NFR-004 (R7) |

## 3. Flow

```text
calling feature (user env) -> conn._run(prompt, tools, record, messages)
  _run: attachments -> UserError; history = list(messages) + system/user -> _run_ai
  _run_ai: client = _get_client_<kind>(tools)    # client holds conn.sudo() for url/model/key
    round 1..10:
      client.handle_message(history)  -> _post -> HTTP
        401/403 -> unauthorised | 429/5xx/529 -> sleep, 1 retry, else busy
        Timeout / ConnError / bad JSON -> timeout / unreachable / unexpected (all UserError)
      no tool_calls        -> return (text, p_tok, c_tok, round)
      each tool_call       -> savepoint{tool._execute_tool} -> reply(result | error | unknown)
    round 11              -> UserError rounds
Admin: Settings list -> row dialog -> web_save ai.connection; Test connection -> _run(max 1 round)
```

## 4. Key files

| Requirements | Key files |
|--------------|-----------|
| FR-001..004, FR-006..009 | `models/ai_connection.py`, `views/ai_connection_views.xml`, `security/ir.model.access.csv` |
| FR-005, FR-007 (tools) | `models/ai_tool.py`, `tools.py`, `data/ai_tool_data.xml` (copied) |
| FR-005, FR-010..014, NFR-001, NFR-004 | `clients/base.py`, `clients/openai_compat.py`, `clients/anthropic.py` |
| FR-015 | `models/res_config_settings.py`, `views/res_config_settings_views.xml` |
| NFR-005 | `i18n/th.po` |

### 4.1 backend

#### `models/ai_connection.py` (fields, key, clients) — FR-001..003, FR-015
```python
# Copyright 2026 Dixmit / Serichai -- License AGPL-3.0 or later. Copied from OCA ai_connection.
class AiConnection(models.Model):
    _name = "ai.connection"
    _description = "AI Connection"
    _max_iterations = 10  # OCA: 50 (FR-009)

    name = fields.Char(required=True)
    kind = fields.Selection(  # other addons: selection_add + _get_client_<kind>
        [("openai", "OpenAI-compatible"), ("anthropic", "Claude")], required=True)
    active = fields.Boolean(default=True)
    url = fields.Char(string="Service Address", groups="base.group_system")
    model = fields.Char(groups="base.group_system")
    temperature = fields.Float(default=0.8)
    api_key = fields.Char(groups="base.group_system")  # never in a view
    api_key_input = fields.Char(
        string="Access Key", compute="_compute_api_key_input",
        inverse="_inverse_api_key_input", groups="base.group_system")
    api_key_set = fields.Boolean(
        string="Key saved", compute="_compute_api_key_set", groups="base.group_system")
    timeout = fields.Integer(default=60, help="Seconds to wait for the AI service.")
    max_tokens = fields.Integer(string="Maximum Answer Length", default=16000)

    def _compute_api_key_input(self):
        self.api_key_input = False  # write-only: the key is never sent back (R9)

    def _inverse_api_key_input(self):
        for connection in self.filtered("api_key_input"):
            connection.api_key = connection.api_key_input

    def _get_client_openai(self, tools):
        # sudo: url/model/api_key are admin-only fields; any internal user may *use* a
        # connection (FR-003). The client never returns them.
        return OpenAICompatClient(self.sudo(), tools)

    def _get_client_anthropic(self, tools):
        return AnthropicClient(self.sudo(), tools)
```
**Tests**: TC-001, TC-002 (`_onchange_kind`, data-model.md), TC-003, TC-004, TC-007

#### `models/ai_connection.py` (loop) — FR-006..009, EC-2
```python
def _run(self, prompt=None, tools=None, record=None, system_prompt=None,
         messages=None, max_iterations=None, attachments=None):
    if attachments:
        raise UserError(self.env._("This AI connection does not support attachments."))
    messages = list(messages or [])  # OCA appended to the caller's list (FR-006)
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    if prompt:
        messages.append({"role": "user", "content": prompt})
    return self._run_ai(messages, tools=tools, record=record, max_iterations=max_iterations)

def _run_ai(self, messages, tools=None, record=None, max_iterations=None):
    self.ensure_one()
    user = self.env.user
    tools = (tools or self.env["ai.tool"]).with_user(user)  # drops a caller's sudo (FR-008)
    record = record.with_user(user) if record else record
    client = getattr(self, f"_get_client_{self.kind}")(tools)
    messages = list(messages)
    max_iterations = max_iterations or self._max_iterations
    prompt_tokens = completion_tokens = 0
    for iteration in range(1, max_iterations + 1):
        response = client.handle_message(messages=messages, temperature=self.temperature)
        messages.append(response["message"])
        usage = response.get("usage") or {}
        prompt_tokens += usage.get("prompt_tokens", 0)
        completion_tokens += usage.get("completion_tokens", 0)
        if not response.get("tool_calls"):
            return (response["message"]["content"], prompt_tokens,
                    completion_tokens, iteration)
        messages.extend(  # every call gets a reply, in order (FR-007)
            self._process_tool_call(tools, call, record) for call in response["tool_calls"])
    raise UserError(self.env._(
        "The AI request did not finish within %(max)s rounds.", max=max_iterations))
```
**Check**: `_run_ai` signature and 4-tuple return unchanged from OCA.
**Tests**: TC-020, TC-022, TC-026

#### `models/ai_connection.py` (one tool call) — FR-007, FR-008, EC-2
```python
def _process_tool_call(self, tools, tool_call, record):
    name = tool_call.get("name")
    tool = tools.filtered(lambda t: t.name == name)[:1]
    if not tool:  # OCA skipped unknown tools
        return self._process_tool_call_result(tool_call, {
            "error": f"Unknown tool {name}", "type": "UnknownTool", "tool": name})
    try:
        with self.env.cr.savepoint():  # a failing tool leaves no partial change
            result = tool._execute_tool(**tool_call["arguments"], record=record)
    except Exception as error:  # noqa: BLE001 -- any failure must be answered (FR-007);
        # the savepoint already rolled back. See plan.md Complexity Tracking.
        _logger.info("AI tool %s failed: %s", name, error)
        result = {"error": str(error), "type": type(error).__name__, "tool": name}
    return self._process_tool_call_result(tool_call, result)

def _process_tool_call_result(self, tool_call, result):
    return {"role": "tool", "tool_call_id": tool_call.get("id"), "name": tool_call.get("name"),
            "content": json.dumps(result, default=str)}
```
**Check**: `**tool_call["arguments"]` sits inside the `try` (raw-string args → error reply).
**Tests**: TC-021, TC-023, TC-024, TC-025, TC-035

#### `models/ai_connection.py` (admin actions) — FR-004, EC-6
```python
def action_test_connection(self):
    self.ensure_one()
    self.check_access("write")  # admins only; no HTTP call otherwise (FR-003)
    self._run(prompt="Reply with the word OK.", max_iterations=1)
    return {"type": "ir.actions.client", "tag": "display_notification", "params": {"type":
        "success", "message": self.env._("Connection to %(model)s works.", model=self.sudo().model)}}
```
`action_clear_api_key()`: same guard, then `self.api_key = False`.
**Tests**: TC-009, TC-010, TC-011, TC-014

#### `clients/base.py` — FR-011..014, NFR-001, NFR-004
```python
RETRY_STATUS = {429, 500, 502, 503, 504, 529}

class AiConnectionClient:  # OCA client.py base, plus shared HTTP helpers
    def handle_message(self, messages=None, **kwargs):
        raise NotImplementedError("Subclasses must implement this method")

    def __init__(self, connection, tools):
        self.connection = connection          # sudo record, never exposed
        self.tools = tools
        self._ = connection.env._

    def _post(self, path, payload, headers):
        conn = self.connection
        for attempt in (1, 2):
            try:
                response = requests.post(f"{conn.url.rstrip('/')}{path}", json=payload,
                                         headers=headers, timeout=conn.timeout)
            except requests.Timeout:
                raise UserError(self._("The AI service did not answer within %(seconds)s "
                                       "seconds.", seconds=conn.timeout)) from None
            except requests.ConnectionError:
                raise UserError(self._("The AI service could not be reached.")) from None
            if response.status_code in (401, 403):
                raise UserError(self._("The AI connection %(name)s is not authorised. "
                                       "Contact an administrator.", name=conn.name))
            if response.status_code in RETRY_STATUS:
                if attempt == 2:
                    raise UserError(self._("The AI service is busy. Try again later."))
                time.sleep(self._retry_after(response))
                continue
            if response.status_code >= 400:
                _logger.warning("AI %s: HTTP %s %s", conn.name, response.status_code,
                                self._scrub(response.text[:500]))
                raise UserError(self._("The AI service rejected the request: %(detail)s",
                                       detail=self._scrub(self._error_detail(response))))
            try:
                return response.json()
            except ValueError:
                raise self._unexpected() from None
```
Also here: `_retry_after()` (header or 1 s, capped at `timeout`), `_scrub()` (key → `***`),
`_unexpected()`, `_check_settings(require_key)` (EC-4, names the missing setting), and
`_tool_schema(schema)` (EC-3, recursive over `properties`/`items`: `date`/`datetime` →
`{"type": "string", "format": "date[-time]"}`, any other non-JSON-Schema type → `string`; R8).
**Check**: no code path formats `headers` or `api_key` into a message or log line.
**Tests**: TC-012, TC-033, TC-050..TC-057

#### `clients/openai_compat.py` — FR-005, EC-6
```python
class OpenAICompatClient(AiConnectionClient):
    def handle_message(self, messages, temperature=None, **kwargs):
        conn = self._check_settings(require_key=False)       # EC-6: key optional
        payload = {"model": conn.model, "messages": [self._wire(m) for m in messages]}
        if self.tools:
            payload["tools"] = [self._wire_tool(t) for t in self.tools]
        if "api.openai.com" in conn.url:                     # R6 (accepted at Gate 2)
            payload["max_completion_tokens"] = conn.max_tokens
        else:
            payload.update(max_tokens=conn.max_tokens, temperature=temperature)
        headers = {"Authorization": f"Bearer {conn.api_key}"} if conn.api_key else {}
        data = self._post("/chat/completions", payload, headers)
        try:
            message = data["choices"][0]["message"]
            calls = [{"id": c["id"], "name": c["function"]["name"],
                      "arguments": self._parse_args(c["function"]["arguments"])}
                     for c in message.get("tool_calls") or []]
            usage = data.get("usage") or {}
        except (KeyError, IndexError, TypeError):
            raise self._unexpected() from None
        message = {"role": "assistant", "content": message.get("content") or "",
                   "tool_calls": calls}
        return {"message": message, "tool_calls": calls, "usage": {k: usage.get(k, 0)
                for k in ("prompt_tokens", "completion_tokens")}}
```
`_wire(m)`: assistant `tool_calls` → `{"id","type":"function","function":{"name","arguments":
json.dumps(args)}}`; `tool` → `{"role","tool_call_id","content"}`. `_parse_args`: `json.loads`,
raw string on `ValueError`.
**Tests**: TC-013, TC-030, TC-031, TC-032, TC-034, TC-035, TC-036

#### `clients/anthropic.py` — differs from `openai_compat.py`
- Key required (`_check_settings(require_key=True)`); headers `x-api-key`,
  `anthropic-version: 2026-10-21`; path `/messages`; `max_tokens` always; never `temperature`.
- `system` messages → top-level `system`; consecutive `tool` messages → one `user` message.
- Assistant replay uses `anthropic_content` verbatim (keeps `thinking` blocks, R5).
```python
def _wire_messages(self, messages):
    system, wire = [], []
    for m in messages:
        if m["role"] == "system":
            system.append(m["content"])
        elif m["role"] == "tool":                         # all results of a round: 1 message
            block = {"type": "tool_result", "tool_use_id": m["tool_call_id"],
                     "content": m["content"], "is_error": self._is_error(m["content"])}
            if wire and self._is_tool_results(wire[-1]):
                wire[-1]["content"].append(block)
            else:
                wire.append({"role": "user", "content": [block]})
        elif m["role"] == "assistant":                    # raw blocks incl. thinking (R5)
            wire.append({"role": "assistant",
                         "content": m.get("anthropic_content") or self._blocks(m)})
        else:
            wire.append({"role": "user", "content": m["content"]})
    return "\n\n".join(system), wire

def _parse(self, data):
    blocks = data["content"]
    text = "".join(b["text"] for b in blocks if b["type"] == "text")   # thinking ignored
    calls = [{"id": b["id"], "name": b["name"], "arguments": b["input"]}
             for b in blocks if b["type"] == "tool_use"]
    if data.get("stop_reason") == "refusal" and not text:
        text = self._("The AI declined to answer.")                     # EC-1
    usage = data.get("usage") or {}
    return {"message": {"role": "assistant", "content": text, "tool_calls": calls,
                        "anthropic_content": blocks},
            "tool_calls": calls,
            "usage": {"prompt_tokens": usage.get("input_tokens", 0),
                      "completion_tokens": usage.get("output_tokens", 0)}}
```
`_parse` runs inside `try/except (KeyError, TypeError)` → `_unexpected()`; `_blocks(m)` builds
`text` + `tool_use` blocks from a neutral assistant message.
**Tests**: TC-040, TC-041, TC-042, TC-043

#### `models/res_config_settings.py` — FR-015
```python
class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    ai_connection_ids = fields.Many2many(
        "ai.connection", string="AI Connections", groups="base.group_system",
        default=lambda self: self.env["ai.connection"].search([]))
```
**Tests**: TC-005, TC-006, TC-008

#### `views/res_config_settings_views.xml` — FR-015, US1.AS5
```xml
<!-- inherit_id base_setup.res_config_settings_view_form -->
<xpath expr="//block[@name='integration']" position="after">
    <block title="AI Connector" id="ai_connector" groups="base.group_system">
        <setting id="ai_connector_connections" class="col-lg-12" string="AI Connections"
                 help="Providers the ERP may use. Open a line to change its key or test it.">
            <field name="ai_connection_ids" nolabel="1">
                <list delete="0">
                    <field name="name"/> <field name="kind"/> <field name="url"/>
                    <field name="model"/> <field name="api_key_set"/>
                </list>
            </field>
        </setting>
    </block>
</xpath>
```
**Tests**: TC-005, TC-006

#### `views/ai_connection_views.xml` — FR-001, FR-004, FR-015
Copied OCA form/list/search/action/menu, renamed to constitution ids (`ai_connection_view_form`,
`_view_list`, `_view_search`, `ai_connection_action`, `ai_connection_menu` under
`ai_connector_menu_root` "AI" in Settings > Technical). Form sheet:
```xml
<header><button name="action_test_connection" type="object" string="Test connection"
                class="btn-primary" groups="base.group_system"/></header>
<sheet>
    <group><field name="name"/> <field name="kind"/></group>
    <group groups="base.group_system">
        <group><field name="url" required="1"/> <field name="model" required="1"/>
            <field name="api_key_input" password="True"
                   placeholder="Enter a new key to replace the saved one"/>
            <field name="api_key_set"/>
            <button name="action_clear_api_key" type="object" string="Remove key"
                    class="btn-link" invisible="not api_key_set"/>  <!-- EC-6 -->
        </group> <group><field name="timeout"/> <field name="max_tokens"/> <field name="temperature"
               invisible="kind == 'anthropic'"/></group></group>
</sheet>
```
**Tests**: TC-004, TC-007

#### `models/ai_tool.py`, `tools.py`, `data/ai_tool_data.xml` — copied unchanged
- Copy of OCA `ai_tool` (header kept): fields `name`, `description`, `model_id`,
  `function_name`, `kind`; `_get_tool_definition`, `_execute_tool` (dispatch below),
  `_ai_get_date`, `_ai_post_message` + `_ai_post_message_parse_body` (optional `markdown`,
  else `plaintext2html`; `html_sanitize`). `tools.py` = OCA `@aitool` (`attrsetter("_ai_tool")`).
- Data records keep OCA ids `current_date`, `post_message`; no `ai.tool` views or menu.
`_execute_tool` is verbatim from `ai/ai_tool/models/ai_tool.py` (generic → model method;
`generic_model` → `record=` kwarg, `ValueError` without record; `record` → method on the record,
`ValueError` on model mismatch).
**Check**: tools run in the user env set by `_run_ai` (`tools.with_user`).
**Implementation deviation**: not fully unchanged. `_get_model_name()` reads `model_id.model`
under a commented `sudo()` (internal users cannot read `ir.model` once tools run as the current
user, FR-008); `_get_tool_definition` and `_execute_tool` use it. Covered by TC-021.
**Tests**: TC-060, TC-061, TC-062, TC-063, TC-021

### 4.2 frontend

Not applicable — no `**/static/**` file; settings list and dialogs are native views.

### 4.3 Config & infra

#### `__manifest__.py` and `security/ir.model.access.csv`
```text
"version": "19.0.1.0.0", "license": "AGPL-3",
"author": "Serichai, Dixmit, Odoo Community Association (OCA)",
"depends": ["mail", "base_setup"], "excludes": ["ai_connection", "ai_tool"],
"external_dependencies": {"python": ["requests"]},
"data": ["security/ir.model.access.csv", "data/ai_tool_data.xml",
         "views/ai_connection_views.xml", "views/res_config_settings_views.xml"],
access_ai_connection_user,model_ai_connection,base.group_user,1,0,0,0
access_ai_connection_system,model_ai_connection,base.group_system,1,1,1,0
access_ai_tool_user,model_ai_tool,base.group_user,1,0,0,0
```
Addons path, gate and `tools/run/run_odoo.sh` unchanged (no `../ai`). **Tests**: TC-003, TC-064

## 5. Data & contracts touched

[data-model.md](./data-model.md) · [ai-connection-api.md](./contracts/ai-connection-api.md)
(Python API, errors, message shape) · [ai-connection-admin.md](./contracts/ai-connection-admin.md)

## 6. Risks, gaps & mismatches

- Deviations: Claude `thinking` blocks replayed and API version `2026-10-21` (solution plan said
  skip / `2023-06-01`, R5); password widget on write-only `api_key_input`, not `api_key` (R9).
- Broad `except Exception` around tool execution (Complexity Tracking).
- Synchronous, non-streaming calls hold the worker up to 2 × timeout per round (retry sleep
  included); long Claude answers may exceed 60 s (admin raises `timeout`). Contract rule: call
  `_run` before writing, so no row locks are held.
- Copy, not extend: OCA `ai_connection`/`ai_tool` must never be installed alongside (same
  `_name`, different xmlids); `excludes` blocks it at install. Upstream OCA fixes are not
  received; tools written for OCA need the `serichai_ai_connector` import path / xmlid prefix.
- Settings list shows active connections only; archived ones stay in the Technical menu.
- Implementation deviations from the snippets above (code is authoritative):
  `_post(url, headers, payload)` takes the full URL and uses `requests.Session().post`, not
  `requests.post(path, payload, headers)`; `_tool_schema(tool)` takes the `ai.tool` record (the
  recursive fix is `_fix_schema(schema)`); `_inverse_api_key_input` invalidates the cached input
  so `web_save` never returns the key (TC-007); the form hides only `temperature` for Claude
  (`max_tokens` stays visible); the OpenAI host check compares `urlparse(url).hostname ==
  "api.openai.com"`, not a substring; non-retried 5xx (e.g. 501) give the "rejected" message.
- Review fixes (behaviour changes): `_run` puts `system_prompt` first, before the caller's
  history (CR3); a caller's `max_iterations` is clamped to at most 10, lower values are kept
  (QE4, NFR-004); an empty assistant history message is sent to Claude as a `(no answer)`
  text block, not dropped, so user/assistant turns keep alternating (CR9); redirects are
  not followed and a 3xx gives its own "redirect" message (QE5); psycopg2
  `OperationalError` (serialization failure, lock not available) raised by a tool is
  re-raised so Odoo retries the request, not answered to the AI (CR7).

## 7. Open questions

None (Gate 2 answered the previous three).
