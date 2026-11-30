# Feature Specification: AI Connector

| Feature Branch | Created | Status | Owner |
|---|---|---|---|
| `014-ai-connector` | 2026-11-30 | Draft | Serichai ERP team |

**Input**: User description: "An AI connector for the Serichai ERP, built on the community AI
connection and AI tool add-ons, that lets an administrator configure and test connections to AI
providers (OpenAI-compatible services and Claude) and lets other ERP features run a prompt, with
optional AI actions on a record, through one connection, safely and with clear error messages."

> **How to read this spec.** Business context and scope come first, then user stories with
> their acceptance scenarios, then the requirements and how success is measured. Written in
> business language.

**Terms used in this spec**

- **AI provider**: an outside service that answers prompts (e.g. OpenAI, DeepSeek, Qwen, Claude,
  or a model the company hosts itself).
- **AI connection**: the saved settings the ERP uses to reach one AI provider: provider type,
  service address, model, access key, waiting time limit and maximum answer length.
- **Access key**: the secret the provider issues to the company to authorise and bill its usage.
- **AI action** (tool): an ERP operation the AI may ask to perform during a request, such as
  posting a message on a record. Actions are registered by ERP features, not by this one.
- **AI request**: one prompt sent through a connection by an ERP feature, which may involve
  several back-and-forth rounds with the AI while it asks for actions, and ends with an answer.
- **Calling feature**: any other ERP feature that uses the connector to get an AI answer.

---

## 💼 Business Context *(mandatory)*

### Current State

The ERP has no way to use AI. The community AI add-ons are available to the company: one
registers ERP actions an AI may perform, the other runs the conversation with an AI. Neither
ships a way to talk to an actual AI provider, so no AI connection can be created today.

### Problem / Opportunity

Planned features (summaries of tasks, drafting messages, production assistance) need a single,
trusted way to reach an AI provider. The community conversation logic also has defects: it
changes the conversation history it was handed, leaves some AI action requests unanswered
(which makes the provider reject the conversation), and allows up to 50 rounds per request,
which can run up cost. Building each feature's own provider link would duplicate effort and
spread access keys around.

### Desired Outcome

An administrator sets up one or more AI connections in the ERP and confirms each works with one
click. Any ERP feature can then send a prompt through a chosen connection, optionally let the AI
act on a record within the user's own permissions, and receive the answer or a clear error,
without ever exposing the access key.

---

## 📈 Business Value

### Before / After

| Situation | Before | After |
|---|---|---|
| Connecting the ERP to an AI provider | Not possible | Administrator configures and tests it in minutes |
| Building an AI-assisted feature | Each feature would need its own provider link and key handling | Features reuse one connector and only write their own prompt and actions |
| AI performing an action on a record | Conversation can break; changes may be left half-done | Every action gets an answer; a failed action leaves no partial change |
| Provider problem (wrong key, overload, slow) | Unclear technical failure | Clear message the user understands; key never shown |

---

## 📐 Scope *(mandatory)*

### In Scope

- AI connections to OpenAI-compatible providers (OpenAI, DeepSeek, Qwen, self-hosted models)
  and to Claude.
- Connection settings: service address, model, access key (administrators only), waiting time
  limit and maximum answer length; a "Test connection" check.
- An "AI Connector" section on the ERP Settings page where administrators enter and manage
  provider credentials and connection details, without going through technical menus.
- A shared way for calling features to run an AI request through one connection, with optional
  AI actions on a record, and get the answer back.
- Reliable request handling: caller's history left unchanged, every action request answered,
  actions run with the current user's permissions, failed actions leave no partial change,
  at most 10 rounds per request.
- Clear, safe error messages for provider problems.
- Automated checks that never contact a real provider.

### Out of Scope

- Logging of AI requests and cost tracking (later extension).
- Automatic routing or fallback between providers.
- Running AI requests in the background.
- Encrypting stored access keys (protected by administrator-only visibility instead).
- The community webhook bridge to external AI systems.
- Any feature that end users see, such as a "Summarise" button; those are separate features
  built on this connector.

---

## 👤 User Stories & Acceptance Scenarios *(mandatory)*

### US1: Configure and test an AI connection · 🔴 P1

**As an** ERP administrator, **I want** to set up a connection to an AI provider and check it
works **so that** ERP features can use AI without each one handling provider details.

**Why P1**: Nothing else works without a connection; it is the MVP.

**Independent test**: Create a Claude connection and an OpenAI-compatible connection with valid
settings, press "Test connection" on each and see a success message.

| ID | Given | When | Then |
|---|---|---|---|
| US1.AS1 | An administrator with a valid access key | They create a connection, choose "Claude" or "OpenAI-compatible", and fill address, model and key | The connection is saved, with a default waiting time limit and maximum answer length |
| US1.AS2 | A saved connection with valid settings | The administrator presses "Test connection" | A success message confirms the provider answered |
| US1.AS3 | A saved connection with a wrong access key | The administrator presses "Test connection" | A message says the provider refused the access key; the key itself is not shown |
| US1.AS4 | A connection exists | A user who is not an administrator opens it | They cannot see or change the access key, and cannot change the connection |
| US1.AS5 | An administrator on the ERP Settings page | They open the "AI Connector" section, add or edit a connection's provider type, service address, model and access key, and save | The credentials are saved and used by that connection; the key is shown masked, never in readable form; users who are not administrators do not see the section |

---

### US2: Run an AI request with actions on a record · 🟠 P2

**As a** calling feature acting for a user, **I want** to send a prompt through a chosen
connection, optionally allowing AI actions on a record, **so that** I get a usable answer and
any actions are done correctly and safely.

**Why P2**: This is the value delivered to later features; it needs US1 first.

**Independent test**: With a simulated provider, run a request on a task that asks the AI to
post a message; confirm the answer is returned, the message is posted as the current user, and
the conversation history handed in is unchanged.

| ID | Given | When | Then |
|---|---|---|---|
| US2.AS1 | A working connection | A calling feature sends a prompt with no actions | The answer text and the amount of usage are returned |
| US2.AS2 | A working connection and an action allowed on a record | The AI asks for that action | The action runs as the current user, its result goes back to the AI, and the final answer is returned |
| US2.AS3 | A calling feature passes an existing conversation history | The request completes | The history it passed in is exactly as before |
| US2.AS4 | The AI asks for an action that fails or does not exist | The request continues | The AI is told the action failed or is unknown, the conversation continues, and the failed action leaves no change behind |
| US2.AS5 | The current user lacks permission for what an action does | The AI asks for that action | The action is refused as for that user; nothing is changed; the AI is told it failed |
| US2.AS6 | The AI keeps asking for actions | The request reaches 10 rounds | The request stops and the user is told it did not finish |

---

### US3: Clear and safe handling of provider problems · 🟡 P3

**As a** user of an AI-assisted feature, **I want** provider problems explained in plain words
**so that** I know whether to retry or contact the administrator, and the company's key stays
secret.

**Why P3**: Basic failures already stop the request in US1/US2; this story makes them clear,
retries brief overloads and guarantees the key is never exposed.

**Independent test**: With a simulated provider, return "refused key", "too busy" (twice),
"too busy then fine" and "no answer in time"; check each message and that the key appears
nowhere.

| ID | Given | When | Then |
|---|---|---|---|
| US3.AS1 | The provider refuses the access key | A request runs | The user sees that the AI connection is not authorised and to contact an administrator |
| US3.AS2 | The provider is briefly busy, then answers | A request runs | The system tries once more, after any wait the provider asks for, and returns the answer |
| US3.AS3 | The provider is still busy on the second try | A request runs | The user sees that the AI service is busy and to try again later |
| US3.AS4 | The provider does not answer within the waiting time limit | A request runs | The user sees that the AI service did not answer in time |
| US3.AS5 | Any provider error | The message is shown or recorded | The access key appears in no message shown or recorded |

---

## ⚠️ Edge Cases *(mandatory)*

| ID | Situation | Expected behavior |
|---|---|---|
| EC-1 | The AI declines to answer (refusal) | Its text is returned as the answer, not treated as an error |
| EC-2 | The AI asks for several actions in one round, one of which fails | Each request gets its own reply; only the failed one's changes are undone |
| EC-3 | An action's description uses a value type the provider does not accept (e.g. a date) | It is described to the provider in an accepted form, so the request is not rejected |
| EC-4 | A connection's address, model or key is missing | Test connection or a request fails with a message naming the missing setting, not a technical error |
| EC-5 | The provider returns an unreadable or unexpected reply | The user sees that the AI service returned an unexpected answer; nothing is changed |
| EC-6 | A self-hosted model needs no access key | The connection works with the key left empty |

---

## 📋 Requirements *(mandatory)*

### Functional Requirements

| ID | Requirement | Traces to |
|---|---|---|
| FR-001 | Administrators MUST be able to create AI connections of type "OpenAI-compatible" (covering OpenAI, DeepSeek, Qwen and self-hosted models) or "Claude", with service address, model, access key, waiting time limit and maximum answer length | US1, EC-6 |
| FR-002 | The waiting time limit MUST default to 60 seconds and the maximum answer length to 16,000 units of text (tokens) | US1.AS1 |
| FR-003 | Only administrators MUST be able to see or change the access key and change connections, wherever they are managed (including the Settings page); other internal users may only use connections | US1.AS4, US1.AS5 |
| FR-004 | Administrators MUST be able to press "Test connection", which sends one short prompt and shows success or the provider's problem in plain words | US1.AS2, US1.AS3 |
| FR-005 | Calling features MUST be able to run an AI request through one chosen connection with a prompt, an optional instruction for the AI's role, optional AI actions and an optional record, and receive the answer text, usage amount and number of rounds | US2.AS1 |
| FR-006 | The system MUST NOT modify the conversation history a calling feature passes in | US2.AS3 |
| FR-007 | Every AI action request MUST receive a reply sent back to the AI, including when the action fails or is unknown | US2.AS2, US2.AS4, EC-2 |
| FR-008 | AI actions MUST run with the current user's permissions, and a failing action MUST leave no partial change | US2.AS2, US2.AS4, US2.AS5, EC-2 |
| FR-009 | An AI request MUST stop after at most 10 rounds and tell the user it did not finish | US2.AS6 |
| FR-010 | The system MUST convert action descriptions into a form each provider accepts | EC-3 |
| FR-011 | A refused access key MUST give a plain "not authorised" message without retry | US3.AS1 |
| FR-012 | A busy or overloaded provider MUST be retried exactly once, honouring any wait the provider asks for, then give a plain "busy, try later" message | US3.AS2, US3.AS3 |
| FR-013 | A provider that exceeds the waiting time limit MUST give a plain "did not answer in time" message | US3.AS4 |
| FR-014 | A provider refusal to answer MUST be returned as the answer; an unreadable reply or missing setting MUST give a plain message | EC-1, EC-4, EC-5 |
| FR-015 | Administrators MUST be able to enter and manage AI provider credentials (access key, and the connection's provider type, service address and model as needed) from an "AI Connector" section on the ERP Settings page, without using technical menus; only administrators see this section, and the access key is always shown masked | US1.AS5 |

### Non-Functional Requirements

| ID | Category | Requirement |
|---|---|---|
| NFR-001 | Confidentiality | The access key never appears in any message shown to users or in any recorded error |
| NFR-002 | Confidentiality | Data sent to the AI is read with the current user's permissions, so information hidden from that user (e.g. confidential task notes, product costs) is never sent |
| NFR-003 | Testability | Automated checks cover each provider type, the action rounds and the error cases without contacting any real provider |
| NFR-004 | Cost control | A single request never makes more than 10 rounds plus one retry per round with the provider |
| NFR-005 | Language | New labels and messages are available in Thai |

### Key Entities

| Entity | What it represents | Key information / relationships |
|---|---|---|
| AI connection | How the ERP reaches one AI provider | Name, provider type, service address, model, access key (administrators only), waiting time limit, maximum answer length |
| AI action | An ERP operation the AI may request | Name and description shown to the AI; the operation it performs; may act on a given record. Supplied by other features |
| AI request | One prompt run through a connection | Prompt, optional role instruction, allowed actions, record; result: answer, usage amount, rounds |

---

## 🎯 Success Criteria *(mandatory)*

| ID | Outcome | Target / how measured |
|---|---|---|
| SC-001 | Administrator sets up and confirms a connection | One Claude and one OpenAI-compatible connection configured and tested successfully in under 5 minutes each |
| SC-002 | Action rounds never break the conversation | 100% of simulated runs with a failing and an unknown action complete with an answer |
| SC-003 | No partial changes from failed actions | 0 changes remain from a failed action in simulated runs |
| SC-004 | Runaway requests are bounded | 100% of simulated endless-action runs stop at 10 rounds |
| SC-005 | Key confidentiality | Key found in 0 user messages and 0 recorded errors across all simulated error cases; non-administrators cannot read it |
| SC-006 | Clear errors | Each of the four provider problem types (refused key, busy, slow, unreadable) shows its own plain-language message |
| SC-007 | Checks run offline | The full automated check suite passes with no connection to any real provider |

---

## 🔒 Constraints *(optional)*

- Built on the community AI add-ons already available to the company, extending them rather than
  changing them, under the same open-source licence.
- No new third-party software is added to the server.

## 🔗 Dependencies *(optional)*

- **Hard:** the community AI connection and AI action add-ons must be installed and available to
  the ERP.
- **Soft:** at least one AI provider account (or a self-hosted model) to configure a real
  connection; not needed for automated checks.

## 🚨 Risks *(optional)*

| Risk | Probability | Impact | Mitigation |
|---|---|---|---|
| Business data leaves the company for an outside AI provider | Med | High | Only data the current user may see is sent (NFR-002); choosing providers and models is an administrator decision; self-hosted option available |
| AI-chosen actions change records unexpectedly | Low | High | Actions run with the user's permissions, only the actions a feature allows are offered, failed actions are undone |
| Provider cost overrun | Low | Med | 10-round cap and single retry; cost tracking planned later |
| Access key stored without encryption could be read by anyone with direct access to the stored ERP data or its backups | Low | High | Visible to administrators only; encryption is a later extension |
| A slow provider keeps the user waiting | Med | Low | Waiting time limit per connection, default 60 seconds |

---

## 📝 Assumptions *(mandatory)*

- Only ERP administrators configure connections; any internal user may use them through calling
  features.
- The Settings "AI Connector" section lists the existing connections and lets administrators add
  or edit them there; the full connection page stays available for the less common settings
  (waiting time limit, maximum answer length). Once saved, the access key can be replaced but is
  never displayed again in readable form.
- "Test connection" sends one short prompt, which may incur a negligible provider charge.
- A request waits for the answer (no background processing); the user waits up to the waiting
  time limit per round.
- Usage amounts are returned to the calling feature but not stored by this feature.
- Calling features choose which connection to use; no default or automatic choice is made.
- AI answers are treated as untrusted text by calling features (not executed; cleaned before
  being posted); this connector does not judge answer content.
- The AI's "creativity" setting is not sent to providers that reject it (current Claude models).
- One retry is enough for short provider overloads; longer outages show the "busy" message.

<details>
<summary>👥 Stakeholders (optional)</summary>

| Role | Name / Team | Interest |
|---|---|---|
| Primary users | ERP administrators | Configure and test AI connections |
| Indirect users | Developers of AI-assisted features; their end users | A reliable, safe way to get AI answers |
| Decision maker | Serichai ERP owner | Provider choice, data-sharing and cost |

</details>
