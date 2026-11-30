# Quickstart: AI Connector (014)

## 1. Prerequisites

- OCA `ai_connection` / `ai_tool` are **not** installed in the database (the addon copies their
  code and `excludes` them). `ai/` is not on the addons path.

## 2. Automated checks (no real provider)

```bash
cd /home/odoo/serichai-odoo/odoo
../.venv/bin/python3 odoo-bin --addons-path=addons,../muk_web_theme,../serichai-odoo \
  -d serichai-test-012 -i serichai_ai_connector --test-enable --test-tags /serichai_ai_connector --stop-after-init
```
Expect `0 failed, 0 error(s)` and no `Blocking un-mocked external HTTP request` lines (use `-u`
instead of `-i` once installed).

## 3. Configure as administrator (US1, SC-001: under 5 minutes each)

1. `./tools/run/run_odoo.sh -u serichai_ai_connector` (first time: `-i serichai_ai_connector`).
2. Settings > General Settings > **AI Connector** > Add a line > New:
   name "Claude", type Claude (address prefilled; type the model, e.g. `claude-opus-5-5`), access
   key.
   Save the dialog, then Save the settings.
3. Reopen the line: the key field is empty, "Key saved" is ticked; nothing readable in the
   browser dev tools response for `api_key_input`.
4. Press **Test connection** (from Settings > Technical > AI > AI Connections, or the line's
   dialog): success notification. Repeat with type OpenAI-compatible (e.g. DeepSeek
   `https://api.deepseek.com/v1`, model `deepseek-chat`).
5. Enter a wrong key and test: "not authorised" message without the key.

## 4. Use from a shell (US2)

```bash
./tools/run/run_odoo.sh shell --no-http
```
```python
conn = env["ai.connection"].search([("kind", "=", "anthropic")], limit=1)
task = env["project.task"].search([], limit=1)
history = []
print(conn._run(prompt="Post a one-line greeting on this record.",
                tools=env.ref("serichai_ai_connector.post_message"), record=task, messages=history))
assert history == []      # FR-006
env.cr.rollback()         # do not keep the test message
```
Tools run as the current user (FR-008). `post_message` calls `message_post`, which needs
write access on the record (on `res.partner`, e.g. the "Contact Creation" group); without it
the tool gets an AccessError reply and the AI is told so, instead of the message being posted.

## 5. Negative checks as a non-administrator (US1.AS4, US1.AS5)

Log in as an internal user without Settings rights: no AI Connector block anywhere in Settings;
AI Connection form shows only name and type, no Test connection button.

## 6. Thai (NFR-005)

Switch the admin user to Thai: block title, field labels and the error messages appear in Thai.
