# Quickstart: Executive-Friendly Project Summary Email

From `/home/odoo/serichai-odoo`. Commands use the gate addons path.

## 1. Rename an old installation (once per database, only if affected)

```bash
psql -d <db> -Atc "select name from ir_module_module where name='serichai_project_weekly_summary' and state='installed'"
```

If it prints the name: back up the database, stop the server, run the SQL in `design.md` §4.2 with
`psql -v ON_ERROR_STOP=1`, then continue. This applies to `serichai-test-012` and `serichai-db` today.

## 2. Upgrade and test

```bash
cd odoo && ../.venv/bin/python3 odoo-bin --addons-path=addons,../muk_web_theme,../serichai-odoo \
  -d serichai-test-012 -u serichai_project_ai --test-enable --test-tags /serichai_project_ai --stop-after-init
```

Expect 0 failures and a non-zero test count; the log shows the `19.0.1.1.0` post-migration. A database without the
module uses `-i`.

## 3. Walkthrough (administrator, then another user)

1. Settings > Technical: `web.base.url` is the public ERP address.
2. Project form: the switch and (when on) the recipients sit under Planned Date; no "Weekly AI Summary" tab. Values set
   before the upgrade are still there (US3.AS5).
3. As a Project Manager who is not an administrator: neither field is visible.
4. Open the project's task board > **Send Summary Email**. In Settings > Technical > Emails, before the queue sends it:
   one email, all addresses in To; header, note, four numbers, stages, attention list, link. Compare with a hand count
   (SC-004).

## 4. Real send (spec 008 relay)

With three real mailboxes (Gmail, Outlook, one more), plus one address that does not exist:

- one message each, all addresses shown in To (R1); reply-all reaches the others;
- the real mailboxes receive it although one address bounces (EC-4);
- on a phone: readable without zooming (NFR-001);
- link: signed in with access -> project form; signed out -> login then project; without access -> Discuss.
