# Intent Brief: Weekly AI Project Summary Email

**Status**: Confirmed
**Date**: 2026-12-02

## Problem & Value
Executives have no regular, readable view of how a project's tasks are progressing. They must open the
project and read tasks one by one. A weekly email that summarises the project's tasks and adds an AI
analysis (health, risks, suggested actions) lets them stay informed without logging in, and spot late or
stuck work early. Builds on the AI connector (spec 014).

## Actors & Roles
| Actor | Can | Cannot |
|---|---|---|
| Administrator | Choose the AI connection for this feature; set the weekly send slot; switch the feature on per project; maintain each project's recipient list | — |
| Recipient (executive, internal user) | Receive the weekly email for the projects they are listed on | Change the content; receive it if not on the list |
| Project user (non-recipient) | — | Receive the email unless listed |

## Scope
- **In (must-have)**: opt-in per project (off by default; one project turned on for now); recipient list per
  project (internal users only); one email per project per week, same content for every recipient; fixed weekly
  slot for all projects; task summary + AI analysis; Thai language; graceful behaviour when AI fails; skip when
  the project has no open tasks.
- **In (nice-to-have)**: none agreed.
- **Later (dropped at Gate 2 to keep it simple)**: system-computed sections (finished / overdue / due next week / no
  movement), stage counts, 7-day window, "and N more" caps, activity-based skip rules, double-send guard and run
  history, administrator notification (failures are logged only).
- **Out**: external (non-user) recipients; per-project day/time; per-assignee breakdown; Manufacturing Order
  status; per-recipient personalised content; retry beyond a provider "busy" answer.

## Business Flow
Trigger: weekly slot arrives (Mon 08:00 Bangkok time) →
1. For each active (not archived, not closed), switched-on project with at least one recipient:
2. Collect the project's open tasks (not Done / Cancelled), safe fields only.
3. If the project has no open tasks → skip this project, send nothing.
4. Ask the AI (via the connection chosen by the administrator) to analyse the open tasks and today's date.
5. Send one Thai email to the project's recipient list with the open tasks by stage and the AI analysis.
End state: recipients hold a weekly summary.

## Business Rules
- BR-1: Only projects switched on, active and not closed are considered; default is off.
- BR-2: One email per project per weekly run, sent to the whole recipient list; all recipients see identical content.
- BR-3: Recipients must be internal users.
- BR-4: The summary lists the project's open tasks grouped by stage.
- BR-5: Open = not Done and not Cancelled. The AI works out overdue, upcoming and stuck tasks from the list and today's date.
- BR-6: The AI analysis contains a short overall overview, top risks, suggested next actions and a status rating
  (on track / at risk / late).
- BR-7: The email is written in Thai.
- BR-8: The Confidential Information field and task descriptions are never sent to the AI or included in the email. Task
  properties are sent (recipients are executives who may see them).
- BR-9: If the AI is unavailable, not configured or fails, the email is still sent with the plain summary and a
  short note that AI analysis is unavailable, and the failure is logged. A retry happens only when the
  provider reports it is busy.
- BR-10: A project with no open tasks gets no email.
- BR-11: One AI connection is chosen by an administrator in Settings; it applies to all projects.
- BR-13: The AI's instructions and the format of its answer are defined in one maintained prompt document
  (`prompts/email_summary_prompt.md`, inside the new module), owned by the business, so wording and output format can be changed without
  changing the feature's rules. The email's AI section follows the format that document defines.
- BR-12: The send day/time is one fixed slot (Mon 08:00 Bangkok time), changeable by an administrator.

## Information & Outputs
- Input: the project's open tasks (name, stage, priority, deadline, last update), project recipient list, chosen AI connection.
- Output: one Thai HTML email per project per week: header with project name and date; status rating; AI
  overview; risks and suggested actions; open tasks grouped by stage.
- A log line when AI analysis fails.

## Exceptions & Edge Cases
- Project switched on but empty recipient list → nothing sent (administrator is not required to be told).
- No AI connection chosen, key invalid, provider down/timeout → plain summary + note (BR-9).
- Large projects with many tasks → at most 200 open tasks are used.
- A recipient removed or archived between runs → not emailed.
- Task data contains instructions (prompt injection) → must not change the email's behaviour or recipients.

## Success Measures
- 100% of switched-on projects with open tasks get exactly one email per weekly run.
- 0 emails sent for projects with no open tasks or switched off.
- 0 occurrences of Confidential Information in any email or AI request.
- The email is still delivered in 100% of runs where the AI fails.
- Recipients can read the project's status and top risks in under 2 minutes.

## Assumptions
- The prompt document lives in a `prompts/` folder inside the new module (user decision 2026-12-02); the team writes its first version as part of this feature.
- Window is a rolling 7 days back and 7 days forward from the send time.
- Recipients are executives who may see all tasks in the project, which is why identical content is acceptable;
  the content still excludes Confidential Information and descriptions for everyone.
- The Thai language applies to all fixed text; AI answers are requested in Thai.
- "Only 1 project": feature is per-project and off by default; one project switched on now.

## Open Questions
- If the prompt document is missing or unreadable at send time: send the plain summary with the "AI analysis
  unavailable" note, same as BR-9 (recommended).
- Maximum number of tasks listed per section (recommended: 10, with "and N more").
- Who is the "administrator" notified on AI failure (recommended: users in the system administrator group).

## Parked Technical Notes
- Prompt file path given by the user: `/prompts/email_summary_prompt.md` (system prompt; also defines output format).
  Path does not exist yet; plan must decide the exact location and how it is loaded.
- Reuse `serichai_ai_connector` (`ai.connection._run`); likely a scheduled action and a mail template on
  `project.project`; possibly a new addon or extension of `serichai_project_mo`/`serichai_project_config`.
- Existing pattern: "All MOs done" email in `serichai_project_mo`.
