# Test Design: AI Connector

Spec: `spec.md` · Design: `design.md` · Contracts: `contracts/*.md`

All test files are under `serichai-odoo/serichai_ai_connector/tests/`. No test contacts a real provider
(SC-007): Odoo's runner blocks external HTTP and every test patches `requests.Session.send`.

## 1. Strategy

| Area | Framework / gate | Levels | Coverage target | Location & naming |
|------|------------------|--------|-----------------|-------------------|
| backend | Odoo `TransactionCase`, `@tagged("post_install", "-at_install")`; gate `cd odoo && ../.venv/bin/python3 odoo-bin --addons-path=addons,../muk_web_theme,../serichai-odoo -d serichai-test-012 -i serichai_ai_connector --test-enable --test-tags /serichai_ai_connector --stop-after-init` (use `-u` once installed) | unit (clients), integration (model + ORM + savepoints), security (ACL, groups, arch) | every behavioural FR, P1 scenario and contract error case; >= 85 % of new Python lines when measured with `coverage run odoo-bin ...` (optional, not a gate) | `tests/test_<unit>.py`, methods `test_tcNNN_<what>` |
| frontend | — | none | not applicable: no `**/static/**` file (native views only) | — |

## 2. Layers

| Area | Layer | Source files | Level | Fakes | Test file pattern | Follow |
|------|-------|--------------|-------|-------|-------------------|--------|
| backend | model & security | `models/ai_connection.py` (fields, actions), `models/res_config_settings.py`, `views/*.xml` | integration, security | HTTP (`requests.Session.send`) | `tests/test_ai_connection.py` | `serichai-odoo/serichai_product_catalog/tests/test_product_catalog.py` (arch per role, `AccessError`) |
| backend | agent loop | `models/ai_connection.py` (`_run`, `_run_ai`, `_process_tool_call`) | integration | HTTP; one `ai.tool` method patched to write-then-raise | `tests/test_ai_run.py` | `ai/ai_connection/tests/test_connection.py` (reference only) |
| backend | tools (copied) | `models/ai_tool.py`, `tools.py`, `data/ai_tool_data.xml` | integration | `freezegun` (already in `.venv`) | `tests/test_ai_tool.py` | `ai/ai_tool/tests/test_ai_tool.py` (adapted, reference only) |
| backend | provider clients | `clients/base.py`, `clients/openai_compat.py`, `clients/anthropic.py` | unit (through a real connection record) | HTTP; `time.sleep` | `tests/test_openai_client.py`, `tests/test_anthropic_client.py`, `tests/test_provider_errors.py` | none (new pattern, §5.3) |

Shared fixtures: `tests/common.py` (`AiConnectorCase`, §6).

## 3. Coverage matrix

| Spec item | Priority | TC-IDs | Layer | Area |
|-----------|----------|--------|-------|------|
| US1.AS1 / FR-001 / FR-002 | P1 | TC-001, TC-002 | model & security | backend |
| US1.AS2 / FR-004 | P1 | TC-009 | model & security | backend |
| US1.AS3 / FR-004 / FR-011 | P1 | TC-010, TC-050 | model & security, clients | backend |
| US1.AS4 / FR-003 | P1 | TC-003, TC-004, TC-011 | model & security | backend |
| US1.AS5 / FR-015 / FR-003 | P1 | TC-005, TC-006, TC-007, TC-008 | model & security | backend |
| US2.AS1 / FR-005 | P2 | TC-020, TC-030, TC-031, TC-040, TC-041 | loop, clients | backend |
| US2.AS2 / FR-007 / FR-008 | P2 | TC-021, TC-032, TC-042, TC-061 | loop, clients, tools | backend |
| US2.AS3 / FR-006 | P2 | TC-022 | loop | backend |
| US2.AS4 / FR-007 / FR-008 | P2 | TC-023, TC-024 | loop | backend |
| US2.AS5 / FR-008 / NFR-002 | P2 | TC-025 | loop | backend |
| US2.AS6 / FR-009 / NFR-004 / SC-004 | P2 | TC-026 | loop | backend |
| US3.AS1 / FR-011 | P3 | TC-050 | clients | backend |
| US3.AS2 / FR-012 | P3 | TC-051, TC-057 | clients | backend |
| US3.AS3 / FR-012 / NFR-004 | P3 | TC-052 | clients | backend |
| US3.AS4 / FR-013 | P3 | TC-053 | clients | backend |
| US3.AS5 / NFR-001 / SC-005 | P3 | TC-054, TC-007 | clients, model & security | backend |
| EC-1 / FR-014 | — | TC-043 | clients | backend |
| EC-2 | — | TC-024 | loop | backend |
| EC-3 / FR-010 | — | TC-033 | clients | backend |
| EC-4 / FR-014 | — | TC-012 | model & security | backend |
| EC-5 / FR-014 | — | TC-055, TC-035 | clients | backend |
| EC-6 | — | TC-013 | model & security | backend |
| api#rounds | contract | TC-026 | loop | backend |
| api#missing-setting | contract | TC-012 | model & security | backend |
| api#unauthorised / #busy / #timeout | contract | TC-050, TC-052, TC-053 | clients | backend |
| api#unreachable / #rejected / #unexpected | contract | TC-056, TC-054, TC-055 | clients | backend |
| api#attachments | contract | TC-036 | clients | backend |
| admin#action_test_connection (non-admin) | contract | TC-011 | model & security | backend |
| admin#action_clear_api_key | contract | TC-014 | model & security | backend |
| SC-002 / SC-003 | — | TC-023, TC-024 | loop | backend |
| api#aitool / `_execute_tool` (copied tools) | contract | TC-060, TC-061, TC-062, TC-063 | tools | backend |
| R1 `excludes` OCA modules | — | TC-064 | tools | backend |
| SC-006 | — | TC-050, TC-052, TC-053, TC-055 | clients | backend |

## 4. Test cases

### 4.1 backend

#### 4.1.1 model & security

##### `serichai-odoo/serichai_ai_connector/tests/test_ai_connection.py` — tests `models/ai_connection.py`, `models/res_config_settings.py`, `views/*.xml` — US1

| TC | Spec | Scenario | Given | When | Then | Priority |
|----|------|----------|-------|------|------|----------|
| TC-001 | US1.AS1, FR-001, FR-002 | Create both kinds | admin | creates `openai` and `anthropic` connections with url, model, key | saved; `timeout == 60`, `max_tokens == 16000`; `api_key_set` True | Must |
| TC-002 | FR-001 | Address prefilled | admin, `Form(ai.connection)` | sets `kind` | empty `url` becomes the provider default; a typed url is kept | Should |
| TC-003 | US1.AS4, FR-003 | Non-admin denied | internal user `base.group_user` | reads `api_key`/`api_key_input`/`url`; writes `name`; creates | each raises `AccessError`; reading `name`, `kind` works | Must |
| TC-004 | US1.AS4 | Arch per role | internal user vs admin | `get_views([(False, "form")])` on `ai.connection` | user arch has no `api_key_input`, `url`, `model`, `action_test_connection`; admin arch has all | Must |
| TC-005 | US1.AS5, FR-015 | Settings block for admin | admin; 2 active, 1 archived connection | `get_views` on `res.config.settings`; `default_get(["ai_connection_ids"])` | arch has block `ai_connector` and field `ai_connection_ids`; default = the 2 active ids | Must |
| TC-006 | US1.AS5, FR-003 | Settings hidden for non-admin | user with `base.group_erp_manager`, without `base.group_system` | `fields_get()` on `res.config.settings` | `ai_connection_ids` absent | Must |
| TC-007 | US1.AS5, NFR-001 | Key write-only | admin, connection with key `sk-old` | writes `api_key_input = "sk-new"`, then reads `api_key_input`; writes `api_key_input = False` | `api_key == "sk-new"` (sudo read); `api_key_input` reads `False`; empty input keeps `sk-new` | Must |
| TC-008 | US1.AS5 | Settings save keeps connections | admin | creates `res.config.settings` with `ai_connection_ids` and calls `execute()` | connection count unchanged; no connection unlinked or duplicated | Should |
| TC-009 | US1.AS2, FR-004 | Test connection ok | admin, anthropic connection; fake returns 200 text "OK" | `action_test_connection()` | returns `display_notification` with `type == "success"`; exactly 1 HTTP call with `max_tokens` from record | Must |
| TC-010 | US1.AS3, FR-004 | Test connection wrong key | admin; fake returns 401 | `action_test_connection()` | `UserError` "not authorised"; key absent from message; 1 call | Must |
| TC-011 | FR-003, admin#test | Non-admin cannot test | internal user | `action_test_connection()` | `AccessError`; 0 HTTP calls | Must |
| TC-012 | EC-4, api#missing-setting | Missing setting | connection without url / without model / anthropic without key | `_run("hi")` | `UserError` naming "address" / "model" / "access key"; 0 HTTP calls | Must |
| TC-013 | EC-6 | Self-hosted without key | openai connection, `url=http://llm.local/v1`, no key | `_run("hi")` | answer returned; request has no `Authorization` header | Must |
| TC-014 | admin#clear | Remove key | admin, key set | `action_clear_api_key()` | `api_key_set` False; internal user call raises `AccessError` | Should |

#### 4.1.2 agent loop

##### `serichai-odoo/serichai_ai_connector/tests/test_ai_run.py` — tests `models/ai_connection.py` (`_run`, `_run_ai`) — US2

| TC | Spec | Scenario | Given | When | Then | Priority |
|----|------|----------|-------|------|------|----------|
| TC-020 | US2.AS1, FR-005 | No tools | openai connection; fake answers "Hello" with usage 7/3 | `_run("hi", system_prompt="be brief")` | returns `("Hello", 7, 3, 1)` | Must |
| TC-021 | US2.AS2, FR-007, FR-008 | Tool on a record | internal user; partner P; tool `serichai_ai_connector.post_message`; fake: round 1 `tool_calls post_message{"message":"Hi"}`, round 2 "Done" | `conn.with_user(user)._run("post", tools=tool, record=P)` | answer "Done", iterations 2; P has a new message authored by the user's partner; request 2 carries the tool reply with the call id | Must |
| TC-022 | US2.AS3, FR-006 | History untouched | `history = [user, assistant]`; snapshot `deepcopy` | `_run("next", messages=history, tools=tool)` with one tool round | `history == snapshot` and `len(history) == 2` | Must |
| TC-023 | US2.AS4, FR-007, SC-002 | Unknown tool | fake round 1 calls `no_such_tool` | `_run(...)` | request 2 has a tool reply with `"type": "UnknownTool"`; final answer returned | Must |
| TC-024 | US2.AS4, EC-2, FR-008, SC-003 | Failing tool rolled back | `_ai_post_message` patched to post then raise; fake round 1 calls `get_date` and `post_message` | `_run(..., record=P)` | 2 tool replies in call order; second has `"error"`; P message count unchanged; answer returned | Must |
| TC-025 | US2.AS5, FR-008, NFR-002 | User rights, sudo dropped | internal user; tool patched to `record.write({"name": "X"})`; record = `res.company` passed as `.sudo()`, tools `.sudo()` | `conn.with_user(user)._run(...)` | company name unchanged; tool reply `"type": "AccessError"` | Must |
| TC-026 | US2.AS6, FR-009, NFR-004, api#rounds | Endless tool calls | fake always returns a `get_date` call | `_run(...)` | `UserError` "did not finish within 10 rounds"; exactly 10 HTTP calls | Must |

#### 4.1.3 tools (copied from OCA `ai_tool`)

##### `serichai-odoo/serichai_ai_connector/tests/test_ai_tool.py` — tests `models/ai_tool.py`, `tools.py` — US2

| TC | Spec | Scenario | Given | When | Then | Priority |
|----|------|----------|-------|------|------|----------|
| TC-060 | api#aitool | Definition and generic tool | `current_date`; `freeze_time("2024-01-01")` | `_get_tool_definition()`; `_execute_tool()` | definition has `name`, `inputSchema.type == "object"`, `outputSchema.type == "object"`; result `{"date": "2024-01-01"}` | Must |
| TC-061 | US2.AS2, api#aitool | post_message posts sanitised body | partner P | `post_message._execute_tool(message="Hi <script>x</script>", record=P)` | one new message containing "Hi" and no `<script>` | Must |
| TC-062 | api#aitool | Missing record | `post_message` | `_execute_tool(message="Hi")` | `ValueError` | Must |
| TC-063 | api#aitool | Wrong record model | `post_message` with `kind = "record"` (model `ai.tool`), record = partner | `_execute_tool(message="Hi", record=P)` | `ValueError` "does not match" | Should |
| TC-064 | R1 | OCA modules excluded | installed `serichai_ai_connector` | read `ir.module.module` exclusions of `serichai_ai_connector` | `ai_connection` and `ai_tool` listed | Should |

#### 4.1.4 provider clients

##### `serichai-odoo/serichai_ai_connector/tests/test_openai_client.py` — tests `clients/openai_compat.py`, `clients/base.py` — US2

| TC | Spec | Scenario | Given | When | Then | Priority |
|----|------|----------|-------|------|------|----------|
| TC-030 | FR-005 | Request shape | `url=https://api.deepseek.com/v1`, key `sk-test` | `_run("hi", system_prompt="s", tools=get_date)` | POST `.../chat/completions`; `Authorization: Bearer sk-test`; body `model`, system+user messages, `max_tokens`, `temperature`, one `function` tool; `timeout=60` | Must |
| TC-031 | FR-005 | Response normalised | fake tool call with `arguments` JSON string | `handle_message` | `tool_calls[0]["arguments"]` is a dict; same list inside `message`; usage mapped | Must |
| TC-032 | US2.AS2 | Replay | 2-round tool run | request 2 inspected | assistant `tool_calls` as `function` with JSON string args; `tool` message with `tool_call_id` | Must |
| TC-033 | EC-3, FR-010 | Schema fix | tool whose schema has `{"type": "date"}` nested in `properties`/`items` | `_tool_schema` via request body | `{"type": "string", "format": "date"}`; unknown type → `string`; valid types unchanged | Must |
| TC-034 | FR-005 | Official OpenAI host | `url=https://api.openai.com/v1` | `_run("hi")` | body has `max_completion_tokens`, no `max_tokens`, no `temperature` | Should |
| TC-035 | EC-5 | Bad tool arguments | fake returns `arguments: "{not json"` then "ok" | `_run(..., tools=get_date)` | tool reply has `"type": "TypeError"`; answer "ok" | Should |
| TC-036 | api#attachments | Attachments refused | text attachment | `_run("x", attachments=att)` | `UserError` "does not support attachments"; 0 calls | Should |

##### `serichai-odoo/serichai_ai_connector/tests/test_anthropic_client.py` — tests `clients/anthropic.py` — US2

| TC | Spec | Scenario | Given | When | Then | Priority |
|----|------|----------|-------|------|------|----------|
| TC-040 | FR-005 | Request shape | anthropic connection, key `sk-ant-test` | `_run("hi", system_prompt="s", tools=get_date)` | POST `.../messages`; `x-api-key`, `anthropic-version: 2026-10-21`; top-level `system == "s"`; `max_tokens == 16000`; no `temperature`; tool has `input_schema` | Must |
| TC-041 | FR-005 | Response normalised | fake content `[thinking(""), text "A", text "B"]`, usage 5/2 | `_run("hi")` | answer `"AB"` (thinking ignored); `(5, 2)` tokens | Must |
| TC-042 | US2.AS2, FR-007 | Replay with thinking | round 1 `[thinking{signature}, tool_use x2]`; one tool fails | request 2 inspected | assistant content equals round-1 blocks exactly; one `user` message with 2 `tool_result` blocks, ids matching, failing one `is_error: true` | Must |
| TC-043 | EC-1, FR-014 | Refusal | fake `stop_reason: "refusal"` with text "I can't help" | `_run("x")` | returns "I can't help", no exception; empty text → "The AI declined to answer." | Must |

##### `serichai-odoo/serichai_ai_connector/tests/test_provider_errors.py` — tests `clients/base.py` — US3 (each TC runs for both kinds via `subTest`)

| TC | Spec | Scenario | Given | When | Then | Priority |
|----|------|----------|-------|------|------|----------|
| TC-050 | US3.AS1, FR-011, api#unauthorised | Refused key | fake 401, then 403 | `_run("hi")` | `UserError` "not authorised ... administrator"; 1 call each (no retry) | Must |
| TC-051 | US3.AS2, FR-012 | Busy then ok | fake 529 `retry-after: 2`, then 200 | `_run("hi")` | answer returned; 2 calls; `sleep` called with 2 | Must |
| TC-052 | US3.AS3, FR-012, api#busy | Busy twice | fake 503, 503 | `_run("hi")` | `UserError` "busy"; exactly 2 calls | Must |
| TC-053 | US3.AS4, FR-013, api#timeout | Timeout | fake raises `requests.Timeout`; `timeout=15` | `_run("hi")` | `UserError` "within 15 seconds"; request sent with `timeout=15`; 1 call | Must |
| TC-054 | US3.AS5, NFR-001, api#rejected | Key never leaks | fake 400 body echoing the key; plus each case of TC-050..053, 055 | `_run`, capturing `odoo.addons.serichai_ai_connector` logs | key absent from every exception message and log record; `***` in place | Must |
| TC-055 | EC-5, FR-014, api#unexpected | Unreadable reply | fake 200 `text/html`; fake 200 JSON without `choices`/`content` | `_run("hi")` | `UserError` "unexpected answer"; no record changed | Must |
| TC-056 | api#unreachable | Unreachable | fake raises `requests.ConnectionError` | `_run("hi")` | `UserError` "could not be reached" | Should |
| TC-057 | FR-012 | Retry wait bounds | 429 without header; 429 `retry-after: 999`, `timeout=60` | `_run("hi")` | `sleep(1)`; `sleep(60)` | Could |

## 5. Unit test implementation per layer

### 5.1 backend · model & security — TC-003

Follows: `serichai-odoo/serichai_product_catalog/tests/test_product_catalog.py`

```python
# TC-003: non-admin cannot read the key or change a connection
@tagged("post_install", "-at_install")
class TestAiConnection(AiConnectorCase):
    def test_tc003_non_admin_denied(self):
        conn = self.connection_anthropic.with_user(self.user_internal)
        self.assertEqual(conn.name, "Claude test")           # may use it
        for field in ("api_key", "api_key_input", "url"):
            with self.subTest(field=field), self.assertRaises(AccessError):
                conn.read([field])
        with self.assertRaises(AccessError):
            conn.write({"name": "Changed"})
        with self.assertRaises(AccessError):
            self.env["ai.connection"].with_user(self.user_internal).create(
                {"name": "x", "kind": "openai"})
```

**Shape**: `AiConnectorCase` users/connections; one TC per method, `subTest` for variants.

### 5.2 backend · agent loop — TC-024

Follows: `ai/ai_connection/tests/test_connection.py`

```python
# TC-024: one of two tool calls fails; only its change is undone, both get a reply
def test_tc024_failing_tool_rolled_back(self):
    def post_then_fail(tool, message=None, record=None, **kwargs):
        record.message_post(body="partial")
        raise ValueError("boom")

    tools = self.env.ref("serichai_ai_connector.current_date") | self.env.ref("serichai_ai_connector.post_message")
    before = len(self.partner.message_ids)
    with patch.object(type(self.env["ai.tool"]), "_ai_post_message", post_then_fail), \
            self.mock_http(self.openai_tool_calls(("get_date", {}), ("post_message", {})),
                           self.openai_text("done")) as calls:
        answer, *_ = self.connection_openai._run("go", tools=tools, record=self.partner)
    replies = [m for m in calls[1].json["messages"] if m["role"] == "tool"]
    self.assertEqual([r["tool_call_id"] for r in replies], ["call_1", "call_2"])
    self.assertIn("date", json.loads(replies[0]["content"]))
    self.assertEqual(json.loads(replies[1]["content"])["type"], "ValueError")
    self.partner.invalidate_recordset(["message_ids"])
    self.assertEqual(len(self.partner.message_ids), before)
    self.assertEqual(answer, "done")
```

**Shape**: `mock_http(*responses)` yields captured requests (`.url`, `.headers`, `.json`).

### 5.3 backend · tools (copied) — TC-061

Follows: `ai/ai_tool/tests/test_ai_tool.py` (adapted)

```python
# TC-061: post_message posts on the record, with the body sanitised
@tagged("post_install", "-at_install")
class TestAiTool(AiConnectorCase):
    def test_tc061_post_message_sanitised(self):
        tool = self.env.ref("serichai_ai_connector.post_message")
        before = self.partner.message_ids
        result = tool._execute_tool(message="Hi <script>alert(1)</script>",
                                    record=self.partner)
        new = self.partner.message_ids - before
        self.assertEqual(result, {})
        self.assertEqual(len(new), 1)
        self.assertIn("Hi", new.body)
        self.assertNotIn("<script>", new.body)
```

**Shape**: no HTTP; tools called directly as OCA's tests do.

### 5.4 backend · provider clients — TC-051

Follows: new pattern

```python
# TC-051: busy once, retried after retry-after, then answered
def test_tc051_busy_then_ok(self):
    for conn, ok in ((self.connection_openai, self.openai_text("hi")),
                     (self.connection_anthropic, self.anthropic_text("hi"))):
        with self.subTest(kind=conn.kind), \
                patch("odoo.addons.serichai_ai_connector.clients.base.time.sleep") as sleep, \
                self.mock_http(self.http_error(529, headers={"retry-after": "2"}), ok) as calls:
            answer, *_ = conn._run("hello")
        self.assertEqual(answer, "hi")
        self.assertEqual(len(calls), 2)
        sleep.assert_called_once_with(2.0)
```

**Shape**: response builders in `AiConnectorCase`; `sleep` always patched; kinds via `subTest`.

## 6. Test data & mocking

| Data set | Description | Source | Used by |
|----------|-------------|--------|---------|
| Users | `user_admin` (`base.group_system`), `user_internal` (`base.group_user`), `user_erp_manager` | `AiConnectorCase.setUpClass` via `new_test_user` | TC-003..014, 021, 025 |
| Connections | `connection_openai` (DeepSeek URL, key `sk-test-openai-123`), `connection_anthropic` (key `sk-ant-test-456`), one archived | `AiConnectorCase.setUpClass` | all |
| Partner | `res.partner` "AI Test" with chatter | `setUpClass` | TC-021, 024 |
| Tools | `serichai_ai_connector.current_date`, `serichai_ai_connector.post_message` | `data/ai_tool_data.xml` | TC-021..026, 030..035, 060..063 |
| Provider payloads | `openai_text`, `openai_tool_calls`, `anthropic_text`, `anthropic_tool_use(thinking=True)`, `http_error(status, body, headers)` builders returning `requests.Response` | `tests/common.py` | all HTTP tests |

| Dependency | Strategy | Layers | Rationale |
|------------|----------|--------|-----------|
| HTTP (`requests.Session.send`) | fake: `mock_http(*items)` context manager patches `send`, pops a queued `Response` or raises a queued exception, records `PreparedRequest` (`url`, `headers`, decoded `json`, `timeout` kwarg); fails if the queue is over- or under-consumed | all | real `requests.post` path; Odoo blocks un-mocked calls anyway |
| `time.sleep` in `clients.base` | `patch` | clients | no real waiting |
| `ai.tool._ai_post_message` | `patch.object` on the registry class with write-then-raise / forbidden-write functions | loop | real `_execute_tool` dispatch and savepoint |
| ORM, ACL, savepoints, views | real | all | they are what is tested |
| Logs | `assertLogs("odoo.addons.serichai_ai_connector", "DEBUG")` plus a dummy log line so the context never fails empty | clients | TC-054 |

## 7. Not tested in code

| Spec item | Reason | Covered by |
|-----------|--------|------------|
| SC-001 (setup under 5 min) | timing of a human task | quickstart step 3-4 |
| US1.AS5 masked display / dialog flow in the browser | rendering of native widgets; server side covered by TC-004..008 | quickstart step 3 (browser walkthrough) |
| Real provider compatibility (OpenAI, DeepSeek, Qwen, Claude) | needs accounts and costs money; SC-007 forbids it in tests | quickstart step 4 |
| NFR-005 Thai labels | translation content, not behaviour | quickstart step 6 (switch user to Thai) |
| OCA `ai_connection` demo-model tests | not copied: they test OCA's loop via a registry hack; the fixed loop is covered by TC-020..026 with real kinds | — |
| NFR-002 for calling features' own data reads | no calling feature in scope; the connector side is TC-025 | future features' tests |

## 8. Open questions

None.
