# Guideline: building a new AI feature on `serichai_ai_connector`

Based on the project-task summary prototype (`models/ai_prototype.py`) and the
problems it hit. Follow this for every new feature that calls an AI connection.

## 1. Where the code goes

- **The connector stays generic.** `serichai_ai_connector` knows connections,
  clients, the tool loop and generic tools (`get_date`, `post_message`). It must
  not depend on business addons.
- **Each feature lives in its own addon** (e.g. `serichai_project_ai`) that
  depends on `serichai_ai_connector` plus the addon it works on.
  The prototype lives inside the connector only for testing; it adds `project`
  to the connector's `depends`, so move it out before production.
- One feature = one addon = one spec under `specs/NNN-name/`.

## 2. Anatomy of a feature

```
serichai_<feature>_ai/
  data/ai_tool_data.xml      # ai.tool records
  models/<model>.py          # @aitool functions + entry-point action
  views/<model>_views.xml    # button + result view
  security/ir.model.access.csv
  tests/                     # HTTP mocked
  i18n/th.po
```

The flow is always: **button -> action method -> `connection._run()` -> tools ->
answer -> result dialog.**

## 3. Writing a tool

1. Put an `@aitool` method on the model it reads (`_inherit` it, or `ai.tool`
   for generic ones). Name it `_ai_<verb>_<noun>`.
2. Register it with an `ai.tool` data record. Pick the `kind` deliberately:

   | kind | `record` argument | use for |
   |---|---|---|
   | `generic` | none | no context needed (`get_date`) |
   | `generic_model` | any record passed to `_run` | the tool works on a record of another model (project tasks) |
   | `record` | must be of the tool's own model | the method runs on that record |

3. `description` is the prompt the AI reads to decide when to call the tool:
   say what it returns and when to use it.
4. The AI can only pass the arguments in `input_schema`. **It cannot choose the
   record.** The caller picks the record in `_run(record=...)`; never expect the
   AI to supply an id. (The prototype's first failure was an empty record:
   "Record must be provided for non-generic tools".)
5. Return small, plain, JSON-serializable dicts. Strings, numbers, lists.
   Dates as ISO strings.
6. **Bound the output**: take a `limit`, clamp it (`max(1, min(n, 200))`), and
   return only the fields the prompt needs. Output is billed as tokens and has
   to fit the model's context.
7. Raise a plain exception for bad input. The loop catches it, rolls back the
   tool's changes (savepoint) and tells the AI. Do not return `{"error": ...}`
   by hand.
8. Read-only tools are preferred. A tool that writes (like `post_message`) must
   be reviewed separately: the AI decides when to call it.

## 4. Privacy and permissions (check before every tool)

- **Whatever a tool returns is sent to the external AI provider.** Return only
  data the feature needs. Never return cost, margin, salary, confidential
  fields (e.g. `confidential_description`), keys or personal data the user
  would not normally put in front of that provider. Review each field in the
  returned dict.
- Tools run as the **current user**, so record rules and field groups apply. Do
  not `sudo()` inside a tool to "make it work"; the loop strips a caller's
  `sudo()` on purpose.
- Any internal user may *use* a connection but cannot read its URL, model or
  key. Keep it that way: do not expose connection fields in your views.
- Decide who may press the button (`groups=` on the button, ACL for any
  transient model) instead of leaving it open to all internal users.

## 5. The entry-point action

```python
def action_ai_<do_thing>(self):
    self.ensure_one()                      # work on one explicit record
    connection = self.env["ai.connection"].search([], limit=1)
    if not connection:
        raise UserError(self.env._("No AI connection is configured."))
    text, p_tok, c_tok, rounds = connection._run(
        prompt=PROMPT, system_prompt=SYSTEM_PROMPT,
        tools=self.env.ref("<addon>.<tool_xmlid>"), record=self,
    )
    ...
```

- Keep prompts as **module-level constants**, not inline strings.
- Put the logic on the business model (`project.project`) and keep UI hooks
  (kanban button on `project.task`) as thin wrappers that only resolve the record.
- `_run` returns `(text, prompt_tokens, completion_tokens, rounds)`. Show or log
  the usage while testing.
- Validate before calling the AI: empty record, wrong count, missing
  connection. Fail fast with a `UserError`; do not let the AI discover it.
- Choosing the connection: the prototype takes the first one. For production add
  a setting (a `res.config.settings` Many2one) instead of `search(limit=1)`.
- Language: tell the model explicitly (`"Always answer in English."` or the
  user's `res.lang` name). With no instruction it guessed Portuguese.

## 6. UI pitfalls (learned the hard way)

- **A kanban/list `<header>` button receives only the selected records.** With
  nothing selected, `self` is empty. Get the context from the action
  (`self.env.context.get("default_project_id")`), or use a form/card button
  which has a real record.
- Do not debug with an unconditional `raise` in a loop; use `_logger.info` and
  remove it.
- Never `self.env._(f"...")`: the f-string is evaluated before translation.
  Use `self.env._("Text %(x)s", x=value)`.
- The call is **synchronous** and can take up to the connection `timeout`
  (default 60 s) per round, with up to 10 rounds. For long features, use a
  queued job/cron and notify the user instead of blocking the button.
- Show results in a read-only transient form (`ai.summary.wizard` pattern). AI
  text is untrusted: use `Text`, not `Html`, unless you sanitize.

## 7. Prompts

- Be specific about the output: sections, length, language, what to do when data
  is missing ("say so, do not invent").
- Name the tool in the prompt ("Use the get_project_tasks tool, then ...") so
  the model does not answer from nothing.
- Treat tool output as data. If a field is free text written by users (task
  names, descriptions), it can contain instructions (prompt injection). Never
  give a read-only summary feature a write tool in the same call.

## 8. Testing

Follow `tests/common.py` (`AiConnectorCase`, `mock_http`, `openai_tool_calls`,
`openai_text`). **Never call a real provider in tests.**

Minimum tests for each feature:
1. Happy path: mocked tool call, then text; assert the final text and that the
   tool reply contains the expected data.
2. Empty / invalid record: clear `UserError`, no HTTP call made.
3. No connection configured.
4. Permissions: an internal user without the right group cannot get restricted
   data through the tool (assert the field is absent from the tool reply).
5. Tool failure: the AI receives an error reply and the run still ends.
6. Output limit: more records than `limit` returns `limit`.

Run (adapt the tag): `cd odoo && ../.venv/bin/python3 odoo-bin
--addons-path=addons,../muk_web_theme,../serichai-odoo -d serichai-test-012
-i <addon> --test-enable --stop-after-init --test-tags /<addon>`.

Quick manual check without a provider: patch `_get_client_openai` to return a
fake client (see the shell script pattern used for the prototype) and call the
action from `odoo shell`.

## 9. Pre-merge checklist

- [ ] Feature is in its own addon; connector has no new business dependency
- [ ] Tool `kind` and `description` chosen on purpose; schema documented
- [ ] Tool output is bounded and contains only necessary, non-confidential fields
- [ ] No `sudo()` in tool or action; ACL and button `groups` set
- [ ] Prompts are constants; language stated; "do not invent" instruction present
- [ ] Record and connection validated before calling the AI
- [ ] Button works with nothing selected (context/record resolved explicitly)
- [ ] Strings use `self.env._()` with parameters; Thai labels in `i18n/th.po`
- [ ] Tests 1 to 6 above pass with HTTP mocked
- [ ] Connector's own tests still pass (`/serichai_ai_connector`)
- [ ] Spec added under `specs/` and CLAUDE.md entry updated
