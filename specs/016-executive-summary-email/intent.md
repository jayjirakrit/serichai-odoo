# Intent Brief: Executive-Friendly Project Summary Email

**Status**: Confirmed
**Date**: 2026-12-10

## Problem & Value
The weekly project summary (spec 015) is hard for executives to read: it is a long table of every open task,
and each recipient gets a separate copy, so they cannot discuss it by replying to all. The on/off setting is
also hidden in its own tab on the project. This change makes the email one shared, short, overview-first
message and puts its setting where administrators see it.

## Actors & Roles
| Actor | Can | Cannot |
|---|---|---|
| Administrator | Switch the summary on per project and maintain recipients on the main part of the project form; send it now for one project (unchanged) | — |
| Recipient (internal user on the list) | Receive the email, see who else received it, reply to all | Receive it if not on the list |
| Other users | — | See or change the summary settings |

## Scope
- **In (must-have)**: one shared email per project; on/off setting and recipient list on the main project form
  with the separate tab removed; new compact, executive-friendly email layout in Thai.
- **Out**: anything about the AI analysis being temporarily switched off (including its status rating, actions,
  risks, labels and footer disclaimer; the only wording change is shortening the "AI unavailable" note so it no longer mentions a task list); expand/collapse sections; attachments; changes to who receives the email, when it
  is sent or which projects are included.

## Business Flow
Weekly slot or manual send (unchanged triggers) → collect the project's open tasks → build one email →
send it once, addressed to all eligible recipients → recipients read the overview and open the project in
the ERP for the full task list.

## Business Rules
- BR-1: Each project send produces exactly one email with every eligible recipient in "To", visible to each other.
- BR-2: Who is eligible and when a project is skipped stay as in spec 015.
- BR-3: The summary on/off setting and the recipient list appear on the main part of the project form, under
  Project Manager and Planned Date; the recipient list shows only when the summary is on.
- BR-4: Both settings stay visible and editable to administrators only.
- BR-5: The email reads top to bottom: project header → AI analysis (when available, otherwise a
  shortened note) → key numbers → stage overview → tasks needing attention → link to the project.
- BR-6: Key numbers are open, overdue, due in the next 7 days and high priority. They are shown whether or not
  the AI analysis is available.
- BR-7: The stage overview has one row per stage, in stage order, with total, overdue and high-priority counts.
- BR-8: The attention list shows overdue tasks (oldest first), then tasks due in the next 7 days, then other
  high-priority tasks; at most 10, followed by the number of remaining ones ("and N more").
- BR-9: Each attention line shows task name, stage, deadline and days overdue. "Last updated" is dropped.
- BR-10: The full task list is no longer in the email.
- BR-11: The email stays in Thai and, as in spec 015, never contains task descriptions or Confidential Information.

## Information & Outputs
One Thai email per project, readable on desktop and phone, with the sections in BR-5. Subject unchanged.

## Exceptions & Edge Cases
- No task needs attention → the list is replaced by a short "nothing urgent" line.
- A task with no stage is counted in a "no stage" row.
- A task with no deadline is never overdue or due soon; it appears in the attention list only if high priority.
- One recipient's address bounces → the others still receive it (they share one message).

## Success Measures
- 1 outgoing email per project per send, regardless of the number of recipients.
- An executive can state how many tasks are overdue and which are most urgent within 1 minute of opening it.
- The attention list never exceeds 10 lines, so email length does not grow with the number of tasks.
- Switching the summary on and adding recipients needs no tab change on the project form.

## Assumptions
- Expand/collapse is replaced by the stage overview plus the attention list, because common email apps do not
  support it.
- Recipients can open the project in the ERP from the link.
- Counts cover all open tasks of the project.
- Showing recipients' addresses to each other is acceptable since they are all internal users.

## Parked Technical Notes
- Current send queues one mail with partner recipients; Odoo delivers one copy per partner. A single "To"
  list is needed.
- The AI step is bypassed by a temporary override in `serichai_project_ai/models/project_project.py`. Leave it
  untouched; the new layout must still render correctly when the AI result returns.
- Mail template record is `noupdate`: plan must cover updating it on upgrade.
- The collected task list is capped at 200; counts must not be derived only from the capped list.
- `th.po` and existing tests in `serichai_project_ai` will need updating.
