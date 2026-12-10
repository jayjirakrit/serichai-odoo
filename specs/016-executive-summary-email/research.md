# Research: Executive-Friendly Project Summary Email

No NEEDS CLARIFICATION remain. Paths are relative to `/home/odoo/serichai-odoo/odoo` unless noted. "Verified" =
read in the vendored source; R1 header building was also run with the venv. Nothing was sent to a real server.

## R1. One email with everyone in "To"

**Decision**: set `mail.mail.email_to` to the comma-joined, formatted, de-duplicated addresses; leave
`recipient_ids` and `email_cc` empty.

- `addons/mail/models/mail_mail.py` `_prepare_outgoing_list`: `email_to` yields **one** outgoing entry whose To list
  is `email_split_and_format_normalize(email_to)`; each `recipient_ids` partner yields its own entry (today's copies).
- `odoo/addons/base/models/ir_mail_server.py` `_build_email__` puts the list in `To`; `_prepare_smtp_to_list` takes
  the envelope recipients from To/Cc, filtered by `send_validated_to` (the same normalized list). So one SMTP
  transaction, N `RCPT TO`, one visible To header. Names with commas or Thai text are quoted/encoded correctly.
- **Duplicates**: the To header would repeat a shared address (only the envelope is de-duplicated per header), so we
  de-duplicate by `email_normalize_all` before joining. This also covers a partner holding several addresses.
- **Unparsable address**: dropped. If none remain, nothing is sent (EC-9).
- **Bounces (EC-4)**: a partial `RCPT` refusal does not raise in `smtplib.send_message` (only refusal of all does), so
  the others receive it and the mail counts as sent; the refused address is not reported in Odoo. A later bounce from
  the relay goes to the Return-Path (bounce alias) and affects only that address.
- **Relay (spec 008, Brevo, port 2525)**: ordinary multi-recipient SMTP; each recipient counts against the quota, as
  before. That Brevo keeps the full To header cannot be verified from source: real-send check in quickstart §4.
- **Reply all**: To lists everyone; Reply-To stays the sender/catchall address set by Odoo, so a reply-all also
  includes that address.

Rejected: overriding `_prepare_outgoing_list` (more code, same result); `email_cc` (not "To").

## R2. Updating the `noupdate` template

**Decision**: `migrations/19.0.1.1.0/post-migration.py` calls
`convert_file(env, 'serichai_project_ai', 'data/mail_template_data.xml', None, mode='init', noupdate=True)`; manifest
version `19.0.1.1.0`.

- `odoo/tools/convert.py` `_tag_record` skips an existing record when the **file** says `noupdate` and mode is not
  `init`. So `-u` alone silently keeps the old body, and flipping the `ir_model_data.noupdate` flag would not help.
- With `mode='init'` the record is written in place (same id), the xmlid stays `noupdate`.
- Overwrites any manual edit of this template (body, subject, name): intended, subject is unchanged by FR-015.
- Stored body has only `en_US` in the databases checked. A hand-made `th_TH` version keeps translations only for
  terms still present; new terms fall back to `en_US`.
- Fresh install: migrations do not run; the data file creates the new body.

**Sanitizer**: `mail.template.body_html` is `sanitize='email_outgoing'` (`odoo/orm/fields_textual.py`): tags and
attributes are kept, including `t-*`, `style` and tables; the markup is stored as XML. Verified by running
`html_sanitize` with those options on a sample with `t-foreach` rows and `t-att-href`. No `<style>` block or media
query is used; layout is inline styles only. The rendered `mail.mail.body_html` is a plain text field.

Rejected: delete and recreate in a pre-migration (new id, drops references); copy the body into Python.

## R3. Installed databases still use the old module name (blocker for upgrade)

`serichai-db` and `serichai-test-012` list `serichai_project_weekly_summary` as installed and no
`serichai_project_ai`. Commits `0f4e034`/`8983dd7` renamed the directory and note that "databases with the old module
installed need a rename migration"; none exists. Without it, `-u serichai_project_ai` does nothing, and `-i` creates
a second cron, template and notebook tab beside the old records (double sends, tab not removed, connection setting
lost because the config key changed).

**Decision**: one-off SQL rename of module, xmlids and config key (design.md §4.2), run once per affected database
before `-u`. It cannot be a module migration (the new name is not installed yet). Field columns and the recipient
relation table are unchanged, so FR-005 holds. Rejected: install new then uninstall old (cron/template duplicates,
manual order matters). Production state is unknown: see open question 1.

## R4. AI override and existing tests

- `if True:  # TEMP` stays byte for byte. The template keeps an `ai` branch; only `AI_NOTE` changes (FR-017).
- The AI branch is tested by rendering the template with a hand-built payload, so it holds now and after removal.
- `tests/test_weekly_summary.py` is **entirely commented out** below its constants ("TEMP: all test cases disabled"),
  so the module runs 0 tests today; nothing fails. If re-enabled as is, cases expecting AI calls or AI text
  (override), `recipient_ids`, the task tables and the old note would fail. They are replaced; the still-valid rules
  (access, recipients, skips, manual send) are re-tested.
- The footer (including the AI disclaimer) is left as it is (spec: out of scope).

## R5. All open tasks for the numbers

**Decision**: new `_weekly_summary_overview(today)` reads every open task with 4 fields and no limit, and computes
counts, stage rows and the attention list in one pass. The open domain moves into one method shared with the AI tool,
which keeps `TASK_LIMIT = 200` and its output shape. Rejected: raising the tool cap; `_read_group` (needs separate
queries for each count and Bangkok date bounds).

**High priority**: core `project.task.priority` has `0` Low (default), `1` Medium, `2` High, `3` Urgent
(`addons/project/models/project_task.py`). The 015 email labelled `1` as "high" (and `2`, `3` as normal).
**Decision**: any value above `0` counts (a starred task). `serichai-db` holds only `0` and `1`. Open question 2.

## R6. Project form

**Decision**: replace the notebook page with the two fields placed by `//field[@name='date']` `position="after"`, i.e.
directly under Project Manager and Planned Date; each carries `groups="base.group_system"`.

- `project.project_templates_view_form` is a primary child of `edit_project`, so the template form shows them too, as
  it already shows the tab today.
- Create dialogs (`project_project_view_form_simplified`, quick create) do not inherit `edit_project`: unaffected.
- Other inherits of `edit_project` (`serichai_project_mo`, `hr_timesheet`, `project_account`, `sale_project`) do not
  conflict with the anchor.
- `th.po`: field labels stay; only the `model_terms` reference to the removed page title
  (`edit_project_weekly_summary`) goes. No new translatable string.
- Existing test `tc003` asserts field presence in the arch (commented out); ported to `test_summary_form.py`.

## R7. Link to the project

**Decision**: relative `/mail/view?model=project.project&res_id=<id>`; Odoo makes it absolute with `web.base.url`
(`mail_render_mixin._replace_local_links`, also applied at send).

`addons/mail/controllers/mail.py`: not signed in -> login, then back to the link; with read access -> the project form
in the backend (Tasks button = full list); without read access -> redirected to Discuss, with no error message.
`web.base.url` must be the public ERP address (dev: `http://localhost:8069`).

Rejected: `/odoo/project/<id>/tasks` (opens the list directly, but shows an access error to non-members and bypasses
the standard redirect); portal `access_url` (`/my/projects/<id>`, wrong for internal users).

## R8. "Today" and days overdue in Bangkok

OdooBot has no timezone, so `fields.Date.context_today` returns the UTC date (`odoo/orm/environments.py` `tz`).
**Decision**: the sender sets `self = self.with_context(tz='Asia/Bangkok')`. `date_deadline` is a **Datetime**: it is
converted with `fields.Datetime.context_timestamp(...).date()`, and all rules compare dates only (due today at any
hour = due soon; `days_overdue = today - due date`). Dates print as `dd/mm/yyyy` built in Python, independent of the
sender's language. The same context reaches the AI tool, so its `today` agrees.

## R9. Language of names

Stage names are translatable and are read in the environment language: `en_US` for the cron, the admin's language for
a manual send. Names normally match; unchanged from 015 and left as is (design.md §6).

## R10. Phone readability (NFR-001)

Fluid table (`width="100%"`, `max-width:600px`), four equal key-number cells, a 4-column stage table with short
numeric columns, and attention items as two-line blocks instead of a 4-column table. No expandable content.
