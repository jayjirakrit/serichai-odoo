# Quickstart: Weekly AI Project Summary Email

From `/home/odoo/serichai-odoo` (addons path includes `../serichai-odoo`).

## 1. Install and test

```bash
cd odoo && ../.venv/bin/python3 odoo-bin --addons-path=addons,../muk_web_theme,../serichai-odoo \
  -d serichai-test-012 -i serichai_project_weekly_summary --test-enable \
  --test-tags /serichai_project_weekly_summary --stop-after-init
```

Expect 27 tests, 0 failures. Later runs use `-u` (gate in `plan.md`).

Deployment order: a database that still has the stale prototype views `ai.summary.wizard.form` and `project.task.kanban.ai.summary` (owned by `serichai_ai_connector`, from the removed `ai_prototype_views.xml`) needs `-u serichai_ai_connector` alone first, before installing this addon. Otherwise any new view on the `project.task` kanban fails validation ("action_ai_summarize_project_tasks is not a valid action on project.task"). Unverified here (no such stale views in the throwaway DB).

## 2. Configure (administrator)

1. Settings > General > **AI Connector**: create a connection, press *Test connection* (spec 014).
2. Settings > General > **Weekly Project Summary**: choose that connection; Save.
3. Project > pilot project > page **Weekly Summary**: switch on; add yourself as recipient.
4. Day/time: Settings > Technical > Scheduled Actions > *Weekly Project Summary* (default Monday 08:00 Bangkok).

## 3. Run

Scheduled Actions > *Weekly Project Summary* > **Run Manually**; read the email in Settings > Technical > Emails.
Expect Thai, laid out like `samples/weekly-summary-sample.html` A: banner, two tiles, AI text (overview, risks, actions), open tasks by stage (US1). Running again sends again (no guard).

## 4. Failure and skip

- Clear the connection (or rename `prompts/email_summary_prompt.md`): plain email like sample B (Thai note, no banner); a warning in the log (US2).
- Project with no open tasks (all Done/Cancelled or in a folded stage), or switched off: no email (US4). Set the final pipeline stages Folded in Project > Configuration > Stages.
- Edit the tone in the prompt file: the next run follows it, no restart (US5).

## 5. Confidentiality

Put a marker in a task's *Confidential Information* and in its description: 0 hits in the email body (TC-004, TC-007). A task property value does appear.
