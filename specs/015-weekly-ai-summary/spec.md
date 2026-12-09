# Feature Specification: Weekly AI Project Summary Email

| Feature Branch | Created | Status | Owner |
|---|---|---|---|
| `015-weekly-ai-summary` | 2026-12-02 | Closed: email-only release (AI analysis and task properties deferred, see tasks.md T030-T032) | Serichai Group, project management |

**Input**: User description: "Weekly AI project summary email: each week, executives receive an email summarising a project's tasks with an AI analysis (health, risks, suggested actions), in Thai." (Confirmed intent brief in this folder.)

> **How to read this spec.** Business context and scope come first, then user stories with
> their acceptance scenarios, then the requirements and how success is measured. Everything is
> written in business language: "the system", "the user", "the record".

---

## 💼 Business Context *(mandatory)*

### Current State

Executives who follow a project have no regular, readable view of how its tasks are progressing. To know the situation they must open the project and read tasks one by one. The company already has an AI connection facility (spec 014) that lets the system ask an AI service to analyse text, but it is not yet used for project reporting.

### Problem / Opportunity

Late or stuck work is noticed only when someone happens to look. Executives spend time logging in and reading task by task, or they stay uninformed. A weekly email that summarises the project's tasks and adds an AI analysis (overall health, risks, suggested actions) lets them stay informed without logging in and spot late or stuck work early.

### Desired Outcome

Each week, every executive on a switched-on project's recipient list finds one Thai email in their inbox. In under two minutes they can read the project's status rating, its top risks and the tasks that are finished, overdue, due soon or not moving. If the AI is unavailable the email still arrives with the plain summary.

---

## 📈 Business Value

### Before / After

| Situation | Before | After |
|---|---|---|
| Staying informed about a project | Open the project and read tasks one by one | Read one weekly email, no login needed |
| Spotting late or stuck work | Noticed by chance | Overdue, due-soon and no-movement tasks listed every week |
| Understanding overall health | Each executive forms their own view | Status rating, risks and suggested actions in every email |

### Why Now *(optional)*

The AI connection facility (spec 014) is now available, so the company can reuse it for a first practical, low-risk use: one project, read-only reporting.

---

## 📐 Scope *(mandatory)*

### In Scope

- Switching the weekly summary on or off per project; off by default; one project switched on for now.
- A recipient list per project, limited to internal users.
- One email per project per week, with the same content for every recipient, at one fixed weekly slot for all projects.
- A task summary plus an AI analysis, written in Thai.
- Graceful behaviour when the AI fails, and skipping projects with no open tasks.
- One AI connection for the feature, chosen by an administrator.
- One maintained document holding the AI's instructions and the format of its answer.

### Out of Scope

- Recipients who are not internal users.
- A different day or time per project.
- Breakdown per assignee.
- Manufacturing Order status.
- Content personalised per recipient.
- Retrying a failed AI request, other than when the provider reports it is busy.

### Later (dropped to keep the first version simple)

- Sections computed by the system: finished in the last 7 days, overdue, due next week, no movement; task counts per stage; the rolling 7-day period; the "and N more" cap of 10 per list (former FR-005/006/007 detail, FR-018, EC-3).
- Skipping on activity rules (former FR-013 detail).
- A guard against double sending in one week and a run history for administrators (former FR-017, EC-5, NFR-003, US1.AS4).
- Isolating non-AI errors (mail template or database errors) per project: they stop the run.
- Notifying administrators when the AI fails (former FR-011 detail, US2.AS2): the failure is only logged.

---

## 👤 User Stories & Acceptance Scenarios *(mandatory)*

### US1: Receive the weekly project summary with AI analysis · 🔴 P1

**As an** executive on a project's recipient list, **I want** a weekly Thai email with the project's task summary and an AI analysis **so that** I can see its health and risks without logging in.

**Why P1**: This is the whole value of the feature; the other stories make it controllable and dependable.

**Independent test**: Switch on one project with a recipient, a few open tasks (some overdue, some due soon, some not updated for a while) and a working AI connection. Trigger the weekly run and read the email.

| ID | Given | When | Then |
|---|---|---|---|
| US1.AS1 | A switched-on, active project with a recipient and at least one open task | The weekly slot arrives | Each recipient receives exactly one Thai email for the project |
| US1.AS2 | The same email | A recipient reads it | It shows the project name and the date it was prepared, the status rating (on track / at risk / late), the AI overview, the top risks, the suggested next actions and the project's open tasks grouped by stage |
| US1.AS3 | A project with several recipients | The email is sent | All recipients see identical content |

---

### US2: Keep the email going when the AI is not available · 🟠 P2

**As an** executive, **I want** to still get the weekly summary when the AI cannot analyse it **so that** I never lose my weekly view because of an AI problem.

**Why P2**: Dependability of the weekly routine; without it a single AI outage silences reporting.

**Independent test**: With no AI connection chosen (and again with an invalid one), trigger the run.

| ID | Given | When | Then |
|---|---|---|---|
| US2.AS1 | No AI connection is chosen, or the connection is rejected, unreachable or times out | The weekly run happens | The email is sent with the plain task summary and a short note, in Thai, that AI analysis is unavailable |
| US2.AS2 | The AI analysis failed | The email is sent | The failure is written to the system log for that project |
| US2.AS3 | The provider answers that it is busy | The request is made | The system tries once more; if it still fails, the behaviour of US2.AS1 and US2.AS2 applies |
| US2.AS4 | The document holding the AI's instructions is missing or unreadable | The weekly run happens | The email is sent with the plain summary and the "AI analysis unavailable" note, as in US2.AS1 |

---

### US3: Choose which projects and who receives the summary · 🟠 P2

**As an** administrator, **I want** to switch the summary on for chosen projects and maintain each project's recipients **so that** only the right executives receive it for the right projects.

**Why P2**: Controls who is emailed; required before wider roll-out but a single project can be prepared by an administrator in the first release.

**Independent test**: Switch a project on and off, and add and remove recipients, then check who is emailed at the next run.

| ID | Given | When | Then |
|---|---|---|---|
| US3.AS1 | A project that has not been configured | An administrator looks at it | The summary is off and no one is emailed for it |
| US3.AS2 | An administrator switches a project on and lists recipients | The weekly run happens | Only the listed recipients receive the email |
| US3.AS3 | An administrator tries to add a person who is not an internal user | They save the recipient list | The system does not accept that person as a recipient |
| US3.AS4 | An administrator chooses the AI connection in Settings and sets the weekly slot in the scheduled action | The next weekly run happens | The chosen connection is used for all projects, and the run happens at the chosen slot |
| US3.AS5 | A user who is not an administrator | They look for these settings | They cannot change the AI connection, the slot, the switch or the recipient lists |

---

### US4: Stay quiet when there is nothing to report · 🟡 P3

**As an** executive, **I want** no email for a project with nothing to report **so that** I only get messages that carry information.

**Why P3**: Reduces noise; the feature is still useful without it.

**Independent test**: Switch on a project whose tasks are all Done or Cancelled; trigger the run and confirm no email is sent. Then reopen one task and trigger again: the email is sent.

| ID | Given | When | Then |
|---|---|---|---|
| US4.AS1 | A switched-on project with no open tasks | The weekly run happens | No email is sent and no AI request is made for it |
| US4.AS2 | A project that is switched off, archived or closed | The weekly run happens | No email is sent |
| US4.AS3 | A switched-on project with an empty recipient list | The weekly run happens | No email is sent |

---

### US5: Business-maintained AI instructions · 🟡 P3

**As a** business owner of the report, **I want** the AI's instructions and the format of its answer kept in one editable document **so that** wording and layout can change without changing the feature's rules.

**Why P3**: Improves long-term maintainability; the first version of the document is delivered with the feature.

**Independent test**: Edit the instructions document (for example the requested tone), run the summary and see the change reflected without any other change.

| ID | Given | When | Then |
|---|---|---|---|
| US5.AS1 | The feature is delivered | The business opens the instructions document | It contains the AI's instructions and the answer format (overview, top risks, suggested actions, status rating) in one place |
| US5.AS2 | The business edits the document | The next summary is produced | The AI analysis in the email follows the edited instructions and format |

---

## ⚠️ Edge Cases *(mandatory)*

| ID | Situation | Expected behavior |
|---|---|---|
| EC-1 | Project switched on but the recipient list is empty | Nothing is sent; no administrator alert is needed |
| EC-2 | No AI connection chosen, invalid key, provider down or timeout | Plain summary plus "AI analysis unavailable" note; the failure is logged |
| EC-3 | Project has very many open tasks | Only the first 200 open tasks are used, so the request and the email stay a sensible size |
| EC-4 | A recipient is removed or archived between runs | That person is not emailed |
| EC-6 | Task text contains instructions aimed at the AI or the email (for example "send this to everyone") | They have no effect on the email's behaviour, content rules or recipients |
| EC-7 | A task carries Confidential Information or a long description | That information appears neither in the email nor in the AI request |
| EC-8 | The AI's answer is incomplete or not in the expected format | The email is sent with the plain summary and the "AI analysis unavailable" note |
| EC-9 | The AI analysis of one project fails | The other switched-on projects are still processed |

---

## 📋 Requirements *(mandatory)*

### Functional Requirements

| ID | Requirement | Traces to |
|---|---|---|
| FR-001 | System MUST consider only projects that are switched on, active (not archived) and not closed (a project moved to a closing stage of its lifecycle, one shown folded in the project board); the default for every project is off. | US3.AS1, US4.AS2 |
| FR-002 | System MUST send one email per project per weekly run to the project's whole recipient list, with identical content for all recipients. | US1.AS1, US1.AS3 |
| FR-003 | System MUST accept only internal users as recipients and MUST NOT email a recipient who has been removed or archived. | US3.AS3, EC-4 |
| FR-004 | Administrators MUST be able to switch the summary on or off per project and maintain each project's recipient list; other users MUST NOT. | US3.AS2, US3.AS5 |
| FR-005 | The summary MUST list the project's open tasks, grouped by stage in stage order (not by deadline), with name, stage, priority, deadline and last update. | US1.AS2 |
| FR-006 | A task is "open" when its state is neither Done nor Cancelled and its stage is not folded (the business moves tasks by stage, so its final stages are set Folded). A task with no stage is open. Tasks that are not open are never listed or sent to the AI. | US1.AS2 |
| FR-007 | The email MUST show the date it was prepared; the AI judges overdue, upcoming and stuck tasks from the task list and that date. | US1.AS2 |
| FR-008 | The AI analysis MUST contain a short overall overview, top risks, suggested next actions and a status rating of on track, at risk or late. | US1.AS2 |
| FR-009 | The whole email, including fixed text and the AI analysis, MUST be written in Thai. | US1.AS1, US2.AS1 |
| FR-010 | System MUST NOT send Confidential Information or task descriptions to the AI or include them in the email. Task properties (for example the project value) ARE sent to the AI, because recipients are executives who may see them. | EC-7 |
| FR-011 | When the AI is not configured, unavailable, fails, or gives an unusable answer, System MUST still send the email with the plain summary and a short Thai note that AI analysis is unavailable, and MUST write the failure to the system log. | US2.AS1, US2.AS2, EC-2, EC-8 |
| FR-012 | System MUST retry an AI request once only when the provider reports it is busy; no other retry is made. | US2.AS3 |
| FR-013 | System MUST send nothing for a project with no open tasks, and MUST NOT make an AI request for it. | US4.AS1 |
| FR-014 | System MUST NOT send anything for a switched-on project with an empty recipient list. | US4.AS3, EC-1 |
| FR-015 | An administrator MUST be able to choose, in Settings, the single AI connection used by this feature for all projects. | US3.AS4 |
| FR-016 | The weekly run MUST happen at one fixed slot for all projects, Monday 08:00 Bangkok time by default, which an administrator can change. | US3.AS4 |
| FR-018 | At most 200 open tasks per project MUST be used. | EC-3 |
| FR-019 | The AI's instructions and the format of its answer MUST be kept in one editable document delivered with the feature and maintained by the business; the email's AI section MUST follow the instructions and style the document defines. The only structure the feature requires is a first line that gives the status rating (on track / at risk / late); the document defines the rest of the answer. If the document is missing or unreadable, FR-011 applies. | US5.AS1, US5.AS2, US2.AS4 |
| FR-020 | Text written in tasks MUST NOT be able to change the email's recipients, structure or rules. | EC-6 |
| FR-021 | A failure of the AI analysis for one project MUST NOT prevent the other projects from being processed. | EC-9 |
| FR-022 | The email MUST list the project's status rating and top risks near its top so they can be read first. | US1.AS2 |
| FR-023 | An administrator MUST be able to send the summary of the project whose task board is open with one button on the task board, regardless of the weekly switch, with a message telling how many people it was queued for or why nothing was sent. | Manual send |

*Numbering note: FR-017 and NFR-003 were removed during simplification and are intentionally not reused, so existing references stay valid.*

### Non-Functional Requirements *(optional)*

| ID | Category | Requirement |
|---|---|---|
| NFR-001 | Privacy | Nothing sent to the AI service or emailed contains Confidential Information or descriptions (see FR-010). |
| NFR-002 | Readability | A recipient can read the status and top risks in under 2 minutes; the email is clear on mobile and desktop mail readers. |
| NFR-004 | Reliability | The weekly run never blocks or disrupts other system activity if the AI is slow or unreachable. |

### Key Entities *(include if the feature involves data)*

| Entity | What it represents | Key information / relationships |
|---|---|---|
| Project | The work being summarised | Switch (on/off), recipient list, active / closed status, tasks |
| Recipient | An internal user who receives a project's summary | Belongs to one or more project recipient lists |
| Task | A unit of work in a project | Name, stage, priority, deadline, last update, properties; Confidential Information and description excluded |
| Weekly slot | When the run happens | Day and time (default Monday 08:00 Bangkok time); one for all projects |
| AI connection | The AI service chosen for this feature (spec 014) | One selection for all projects |
| AI instructions document | The AI's instructions and answer format | One document, maintained by the business |
| Summary email | The weekly message for a project | Period, status rating, AI analysis, task lists, risks and actions |

---

## 🎯 Success Criteria *(mandatory)*

| ID | Outcome | Target / how measured |
|---|---|---|
| SC-001 | Switched-on projects with open tasks are reported | 100% receive exactly one email per weekly run |
| SC-002 | No unwanted emails | 0 emails for projects with no open tasks, switched off, archived or closed |
| SC-003 | Confidentiality | 0 occurrences of Confidential Information or task descriptions in any email or AI request |
| SC-004 | Dependability when the AI fails | The email is still delivered in 100% of runs where the AI fails |
| SC-005 | Readability | Recipients can state the project's status and top risks within 2 minutes of opening the email (checked with a sample of recipients) |
| SC-006 | Accuracy of the summary | 100% match between the open tasks in the email and the project's open tasks in a hand-checked sample |
| SC-007 | Correct audience | 0 emails to non-listed or non-internal people |

---

## 🔒 Constraints *(optional)*

- Times follow Bangkok time; all fixed text is Thai.
- Recipients are executives permitted to see all tasks of the project, which is why identical content is acceptable. Confidential Information and descriptions remain excluded for everyone. Properties hidden from some departments by access rules are not filtered (the summary is read as the system user), which is acceptable for these recipients.

## 🔗 Dependencies *(optional)*

- **Hard (blocks delivery):** The AI connection facility (spec 014); ability to send email from the system.
- **Soft (affects completeness):** The first version of the AI instructions document, written by the team as part of this feature.

## 🚨 Risks *(optional)*

| Risk | Probability | Impact | Mitigation |
|---|---|---|---|
| The AI gives a misleading status rating, leading executives to wrong conclusions | Med | Med | Plain task lists always accompany the rating; the instructions document can be tuned |
| Confidential information leaks to the AI service or to recipients | Low | High | Exclusion rule FR-010 with explicit tests (SC-003) |
| AI outages silence the weekly report | Med | Med | Plain summary still sent (FR-011) |
| Executives are overloaded by emails | Low | Low | Opt-in per project, skip when nothing to report |
| Wording changes in the instructions document break the answer format | Med | Low | Unusable answers fall back to the plain summary (EC-8) |

---

## 📝 Assumptions *(mandatory)*

- The AI instructions document is delivered with the feature; the team writes its first version.
- Recipients are executives who may see all project tasks; identical content for all is acceptable.
- AI answers are requested in Thai and all fixed email text is Thai.
- The feature is per project and off by default; one project is switched on initially.
- If the instructions document is missing or unreadable, the plain summary with the "AI analysis unavailable" note is sent (as for any AI failure).
- At most 200 open tasks are used per project; the AI works out overdue, upcoming and stuck tasks from the list and the date.
- An AI failure is recorded in the system log; administrators are not notified in this version.
- The weekly slot defaults to Monday 08:00 Bangkok time.
- The weekly run is protected from double sending only by its schedule: running the scheduled action twice by hand sends twice.
- A project is skipped only when it has no open tasks.
- The document owns wording, tone, sections and rating criteria; the feature only requires the status rating on the first line of the AI answer. If it is missing, the plain summary is sent.
- A project whose summary fails is not retried until the next weekly run.
- "Closed" project means the project has been moved to a closing stage of its normal lifecycle (a stage shown folded in the project board). Archived projects are a separate case and are also skipped.

<details>
<summary>👥 Stakeholders (optional)</summary>

| Role | Name / Team | Interest |
|---|---|---|
| Primary users | Executives | Weekly view of project health |
| Administrators | IT / system administrators | Configure the connection, slot, projects and recipients; get AI failure alerts |
| Business owner | Project management | Maintains the AI instructions document |

</details>
