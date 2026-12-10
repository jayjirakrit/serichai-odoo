# Feature Specification: Executive-Friendly Project Summary Email

| Feature Branch | Created | Status | Owner |
|---|---|---|---|
| `016-executive-summary-email` | 2026-12-10 | Closed: implemented (footer no longer mentions the task list); manual walkthrough and real send not run, see tasks.md T015 | Serichai Group, project management |

**Input**: User description: "Update the weekly project summary email: send one single email to all recipients; move the switch that turns the summary on from its own tab to the main project form; make the email easier for an executive to read." (Confirmed intent brief in this folder.) Expandable and collapsible sections per stage were first asked for and, with the requester's agreement, replaced by a stage overview and a short attention list.

> **How to read this spec.** Business context and scope come first, then user stories with
> their acceptance scenarios, then the requirements and how success is measured. Everything is
> written in business language: "the system", "the user", "the record".

**Terms used in this spec**

| Term | Meaning |
|---|---|
| Open task | A task that is not Done, not Cancelled and not in a closing (folded) stage, as defined in the weekly summary feature (spec 015) |
| Overdue | An open task whose deadline is before the date the email was prepared |
| Due in the next 7 days | An open task whose deadline is the date the email was prepared or one of the 7 days after it |
| High priority | An open task marked as high priority |
| Attention list | The short list in the email of the tasks that most need an executive's attention |
| Eligible recipient | A person on the project's recipient list who is an active internal user with an email address |

---

## 💼 Business Context *(mandatory)*

### Current State

A project can be set to send a weekly summary email to a list of internal users (spec 015), and an administrator can also send it on demand. The email is a long table of every open task, grouped by stage. Each recipient gets a separate copy. The on/off setting and recipient list sit in their own tab on the project.

### Problem / Opportunity

Executives find the email hard to read: they have to go through every task to find what is late or urgent. Because each person gets a separate copy, they cannot discuss it by replying to all. Administrators can easily miss the setting because it is hidden in its own tab.

### Desired Outcome

Each send produces one short email per project, shared by all its recipients, that opens with the overall picture, shows what needs attention and links to the project for the full detail. The summary is switched on and its recipients maintained on the main part of the project form.

---

## 📈 Business Value

### Before / After

| Situation | Before | After |
|---|---|---|
| Finding what is late or urgent | Read through a table of every open task | Key numbers and an attention list of at most 10 tasks |
| Understanding where the work stands | Count tasks stage by stage | One row per stage with totals, overdue and high priority |
| Discussing the summary | Separate copies; no shared thread | One email; reply to all reaches the whole group |
| Setting up a project | Find a separate tab | Switch and recipients on the main part of the project form |

<details>
<summary>🖼️ Visualization: the new email, top to bottom</summary>

```
+------------------------------------------------+
| Project header (name, date prepared)           |
+------------------------------------------------+
| AI analysis, or a short "unavailable" note    |
+------------------------------------------------+
| Open | Overdue | Due in 7 days | High priority |
+------------------------------------------------+
| Stage overview: stage | total | overdue | high |
+------------------------------------------------+
| Needs attention (at most 10), "and N more"     |
|   task | stage | deadline | days overdue       |
+------------------------------------------------+
| Link to open the project in the ERP            |
+------------------------------------------------+
```

</details>

---

## 📐 Scope *(mandatory)*

### In Scope

- One email per project per send, addressed to all eligible recipients together.
- A new compact email layout in Thai: header, AI analysis or note, key numbers, stage overview, attention list and a link to the project.
- Shortening the "AI analysis unavailable" note so that it no longer mentions a list of unfinished tasks.
- The summary on/off setting and recipient list on the main part of the project form; the separate tab is removed.

### Out of Scope

- Anything else about the AI analysis, which is temporarily switched off: its status rating, overview, risks, suggested actions, the footer disclaimer about AI, labels, and when it is switched on again. The only wording change is the shortened "unavailable" note.
- Expandable or collapsible sections in the email, because common email applications do not support them.
- Attachments, including a file with the full task list.
- Changes to who is eligible to receive the email, when it is sent, which projects are included or the email subject.

---

## 👤 User Stories & Acceptance Scenarios *(mandatory)*

### US1: Read the project's situation at a glance · 🔴 P1

**As an** executive on a project's recipient list, **I want** a short email that opens with the key numbers, the stages and the tasks needing attention **so that** I know where the project stands without reading every task.

**Why P1**: Readability is the main complaint and the main value of this change.

**Independent test**: Prepare a project with open tasks in several stages, including overdue, due soon, high-priority and undated ones. Send the summary and compare the email with a hand count.

| ID | Given | When | Then |
|---|---|---|---|
| US1.AS1 | A project with open tasks | A recipient opens its summary | It reads, top to bottom: project header, AI analysis or the shortened "unavailable" note, key numbers, stage overview, attention list, link to the project |
| US1.AS2 | The AI analysis is not available | A recipient opens the summary | The note says that AI analysis is unavailable, without mentioning a list of unfinished tasks; the four key numbers (open, overdue, due in the next 7 days, high priority), the stage overview and the attention list are all shown |
| US1.AS3 | Open tasks in several stages | The email is prepared | The stage overview has one row per stage, in stage order, with total, overdue and high-priority counts |
| US1.AS4 | Overdue tasks, tasks due in the next 7 days and other high-priority tasks | The email is prepared | The attention list shows overdue tasks first (oldest deadline first), then those due in the next 7 days, then the other high-priority tasks |
| US1.AS5 | 14 tasks qualify for the attention list | The email is prepared | The first 10 are listed, followed by a line saying there are 4 more |
| US1.AS6 | A task that is 5 days overdue | It appears in the attention list | Its line shows the task name, stage, deadline and "5 days overdue" (in Thai); no "last updated" date is shown |
| US1.AS7 | The email has been received | The recipient follows its link and is signed in | The project opens in the ERP, where the full task list can be seen |
| US1.AS8 | A project with open tasks that need no attention | A recipient opens the summary | A short "nothing urgent" line appears in place of the attention list |

---

### US2: Share one email among all recipients · 🟠 P2

**As an** executive, **I want** one email addressed to all recipients of the project **so that** I can see who else received it and discuss it by replying to all.

**Why P2**: Enables discussion around the summary; the email is still useful to each reader without it.

**Independent test**: List three recipients on a project, send the summary and check that one email arrives showing all three addresses.

| ID | Given | When | Then |
|---|---|---|---|
| US2.AS1 | A project with three eligible recipients | The summary is sent, at the weekly time or by an administrator | Exactly one email goes out, with all three in "To" and visible to each other |
| US2.AS2 | A recipient has the shared email | They choose "reply to all" | The reply is addressed to the other recipients as well |
| US2.AS3 | The list also contains an archived person, or one without an email address | The summary is sent | That person is not addressed; the others receive the one email |
| US2.AS4 | Two projects with the summary switched on | The weekly send happens | Each project produces its own single email to its own recipients |

---

### US3: Set up the summary on the main project form · 🟡 P3

**As an** administrator, **I want** the summary switch and recipient list on the main part of the project form **so that** I can set up a project without looking for a separate tab.

**Why P3**: Convenience for a small group; the settings already work today.

**Independent test**: Open a project as an administrator, switch the summary on and add a recipient without changing tab; then open it as another user.

| ID | Given | When | Then |
|---|---|---|---|
| US3.AS1 | An administrator opens a project | They look at the main part of the form | The summary switch appears under Project Manager and Planned Date, and the separate summary tab is gone |
| US3.AS2 | The summary is off | The administrator switches it on | The recipient list appears and people can be added |
| US3.AS3 | The summary is on | The administrator switches it off | The recipient list is hidden |
| US3.AS4 | A user who is not an administrator | They open the project | They see neither the switch nor the recipient list and cannot change them |
| US3.AS5 | A project already set up before this change | An administrator opens it afterwards | The switch and recipient list hold the same values as before |

---

## ⚠️ Edge Cases *(mandatory)*

| ID | Situation | Expected behavior |
|---|---|---|
| EC-1 | No open task is overdue, due in the next 7 days or high priority | The attention list is replaced by a short "nothing urgent" line; key numbers and stage overview still appear |
| EC-2 | An open task has no stage | It is counted in a "no stage" row of the stage overview, and shown as "no stage" if it is in the attention list |
| EC-3 | An open task has no deadline | It is never counted as overdue or due soon; it appears in the attention list only if it is high priority |
| EC-4 | One recipient's address bounces | The others still receive the email |
| EC-5 | A task is due on the day the email is prepared | It counts as due in the next 7 days, not as overdue |
| EC-6 | A task is both overdue (or due soon) and high priority | It is listed once in the attention list and counted in each key number it matches |
| EC-7 | A project has more than 200 open tasks | Key numbers, stage overview and attention list still reflect all open tasks |
| EC-8 | A task carries Confidential Information or a description | Neither appears anywhere in the email |
| EC-9 | The project has no open tasks or no eligible recipient | No email is sent, as today |

---

## 📋 Requirements *(mandatory)*

### Functional Requirements

| ID | Requirement | Traces to |
|---|---|---|
| FR-001 | System MUST produce exactly one email for each project send, with every eligible recipient in "To" and visible to each other. This applies to the weekly send and to the administrator's manual send. | US2, EC-4 |
| FR-002 | System MUST keep the existing rules for who is eligible, when a project is sent and when it is skipped (spec 015). | US2, EC-9 |
| FR-003 | System MUST show the summary on/off setting and the recipient list on the main part of the project form, under Project Manager and Planned Date, and MUST remove the separate tab. The recipient list MUST show only when the summary is on. | US3 |
| FR-004 | Only administrators MUST be able to see or change the summary switch and recipient list. | US3 |
| FR-005 | System MUST keep each project's existing switch setting and recipient list when this change is introduced. | US3 |
| FR-006 | The email MUST present, in this order: project header (project name and date prepared), AI analysis (when available, otherwise a note that it is unavailable), key numbers, stage overview, attention list, link to the project. | US1 |
| FR-007 | The email MUST show four key numbers: open tasks, overdue tasks, tasks due in the next 7 days and high-priority tasks, whether or not the AI analysis is available. | US1, EC-5, EC-6 |
| FR-008 | The stage overview MUST have one row per stage that has open tasks, in stage order, with the total, overdue and high-priority counts, plus a "no stage" row when some open tasks have no stage. | US1, EC-2 |
| FR-009 | The attention list MUST contain overdue tasks (oldest deadline first), then tasks due in the next 7 days (nearest deadline first), then other high-priority tasks. Each task appears at most once. | US1, EC-3, EC-6 |
| FR-010 | The attention list MUST show at most 10 tasks and, when more qualify, the number of remaining ones ("and N more"). When none qualify, a short "nothing urgent" line MUST appear instead. | US1, EC-1 |
| FR-011 | Each attention line MUST show the task name, stage, deadline and, for overdue tasks, the number of days overdue. "Last updated" MUST NOT be shown. | US1, EC-2, EC-3 |
| FR-012 | Key numbers, stage overview and attention list MUST be based on all open tasks of the project, however many there are. | US1, EC-7 |
| FR-013 | The email MUST NOT contain the full task list. | US1 |
| FR-014 | The email MUST provide a link that opens the project in the ERP. | US1 |
| FR-015 | All text of the email MUST be in Thai (task, stage and project names appear as entered), and the subject MUST stay unchanged. | US1 |
| FR-016 | The email MUST NOT contain task descriptions or Confidential Information. | US1, EC-8 |
| FR-017 | When the AI analysis is unavailable, the note MUST say so in Thai and MUST NOT mention a list of unfinished tasks. | US1 |

### Non-Functional Requirements

| ID | Category | Requirement |
|---|---|---|
| NFR-001 | Readability | The email is readable on both desktop and phone mail applications without relying on expandable sections. |

### Key Entities *(include if the feature involves data)*

| Entity | What it represents | Key information / relationships |
|---|---|---|
| Project | The work being summarised | Name, summary switch, recipient list, tasks |
| Recipient | An internal user on a project's recipient list | Name and email address; shares one email with the project's other recipients |
| Task | A unit of work in a project | Name, stage, deadline, priority; description and Confidential Information are never shown |
| Summary email | The message for one project send | Header, AI analysis or note, key numbers, stage overview, attention list, link |

---

## 🎯 Success Criteria *(mandatory)*

| ID | Outcome | Target / how measured |
|---|---|---|
| SC-001 | One shared message per project | 1 outgoing email per project per send, whatever the number of recipients |
| SC-002 | Executives grasp the situation quickly | A sample of executives can state how many tasks are overdue and which are most urgent within 1 minute of opening the email |
| SC-003 | The email stays short | The attention list never exceeds 10 lines; the email's length does not grow with the number of tasks |
| SC-004 | The numbers can be trusted | 100% match between the key numbers, stage counts and attention list and a hand count of a sample project |
| SC-005 | Simple setup | An administrator switches the summary on and adds recipients without changing tab on the project form |
| SC-006 | Confidentiality | 0 occurrences of task descriptions or Confidential Information in any summary email |

---

## 🔒 Constraints *(optional)*

- All fixed text is Thai; dates and "days overdue" follow Bangkok time.
- The temporary switching-off of the AI analysis is left exactly as it is (only the wording of its note is shortened); the new layout must also be correct once the analysis returns.

## 🔗 Dependencies *(optional)*

- **Hard (blocks delivery):** The weekly project summary (spec 015) and the system's ability to send email.
- **Replaces from spec 015:** the full open-task list in the email (its FR-005, the 200-task limit as far as it affects the email's content, and the accuracy check on the listed tasks, SC-006). Its other rules stay in force.

## 🚨 Risks *(optional)*

| Risk | Probability | Impact | Mitigation |
|---|---|---|---|
| An important task is not in the attention list (beyond the first 10, or not dated or marked high priority), so executives overlook it | Med | Med | "And N more" line, key numbers and a link to the full list in the ERP |
| "Reply to all" spreads comments on the summary to the whole group when only one person was meant | Low | Low | Recipients are a small internal list chosen by an administrator |

---

## 📝 Assumptions *(mandatory)*

- Expandable sections are replaced by the stage overview and attention list, because common email applications do not support them.
- All recipients are internal users, so showing their addresses to each other is acceptable.
- Recipients can sign in to the ERP; what they see after following the link depends on their normal access rights.
- "Next 7 days" includes the day the email is prepared and the 7 days after it.
- Within the attention list, tasks with the same deadline show high priority first; among the other high-priority tasks, the nearest deadline comes first and undated tasks come last.
- Tasks that are not overdue show no number of days overdue.
- The stage overview omits stages without open tasks and places the "no stage" row last.
- The existing 200-task limit on what the AI analyses is part of the AI analysis and is not changed.
- If two recipients share one email address, that address receives the email once.
