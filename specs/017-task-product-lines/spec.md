# Feature Specification: Task Product Lines

| Feature Branch | Created | Status | Owner |
|---|---|---|---|
| `017-task-product-lines` | 2026-12-13 | Closed: implemented (11 tests pass on serichai-test-012); browser walkthrough not run, see tasks.md T019 | Serichai Group, Project team |

**Input**: User description: "Add a Product sub tab in the project task to allow adding products related to the contract. Each product line shows the product name and quantity. When clicked it navigates to the product page." Decisions: lines also show the unit (always the product's own unit); the click opens the product's Catalog page; quantity 0 allowed, no negatives; the same product may appear on several lines.

---

## 💼 Business Context

### Current State

A task represents a contract. The task has no place that records which products the contract covers or how many of each. The existing "Finish Goods" list on the task serves a different purpose (it drives the creation of manufacturing orders) and is not a record of contract contents.

### Problem / Opportunity

Staff must look in other documents or ask colleagues to learn what a contract includes. This wastes time and invites mistakes.

### Desired Outcome

A "Product" tab on the task lists the contract's products with quantity and unit. Anyone viewing the task can open any listed product's Catalog page in one click.

---

## 📈 Business Value

### Before / After

| Situation | Before | After |
|---|---|---|
| Finding what a contract covers | Ask colleagues or search other documents | Open the task's Product tab |
| Checking details of a contracted product | Search the Catalog by name | One click from the line to the Catalog page |

---

## 📐 Scope

### In Scope

- A "Product" tab on the task.
- Lines with product, quantity and unit.
- Adding, editing and removing lines.
- Opening a product's Catalog page with the open button on its line.

### Out of Scope

- Creating manufacturing orders from these lines. "Finish Goods" stays unchanged and separate.
- Prices, costs and totals.
- The Contract MO report and emails.
- New permission groups.

---

## 👤 User Stories & Acceptance Scenarios

### US1: Record the contract's products · 🔴 P1

**As a** user who can edit tasks, **I want** to list the products a contract covers with their quantities **so that** everyone can see what the contract includes.

**Why P1**: This is the core value; without lines there is nothing to view or open.

**Independent test**: Open a task, add two product lines with quantities, save, reopen the task and confirm both lines remain.

| ID | Given | When | Then |
|---|---|---|---|
| US1.AS1 | A task with no lines | The user opens the Product tab | An empty list ready for adding is shown |
| US1.AS2 | The Product tab is open on an editable task | The user adds a line, picks a product and keeps the proposed quantity | The line shows the product name, quantity 1 and the product's own unit |
| US1.AS3 | A saved line exists | The user changes its quantity or removes it, then saves | The change is kept on the task |
| US1.AS4 | The user is entering a quantity | The user enters a negative number | The system refuses it |
| US1.AS5 | A line exists for a product | The user adds another line for the same product | Both lines are accepted |

---

### US2: Open a product from its line · 🟠 P2

**As a** user viewing a task, **I want** to use the open button on a line **so that** I reach that product's Catalog page at once.

**Why P2**: Adds convenience on top of the recorded list.

**Independent test**: Click a line and confirm the Catalog page of that product opens; use Back and confirm return to the task.

| ID | Given | When | Then |
|---|---|---|---|
| US2.AS1 | A task with product lines | The user clicks the open button on a line | That product's Catalog page opens |
| US2.AS2 | The Catalog page was opened from a line | The user uses the browser Back | The task is shown again |

---

### US3: Internal users manage lines through plain model access · 🟠 P2

**As an** internal user, **I want** to add, change, remove and open product lines **so that** the contract contents are kept up to date.

**Why P2**: Defines who may touch lines. Product lines follow plain model access only, NOT the task's edit rights (explicitly out of scope, see Assumptions).

**Independent test**: Sign in as an internal user and add, change, remove and open a line; a portal user cannot access lines.

| ID | Given | When | Then |
|---|---|---|---|
| US3.AS1 | An internal user | They add, change or remove a line | The system allows it |
| US3.AS2 | Same user | They click the open button on a line | The product's Catalog page opens |

---

## ⚠️ Edge Cases

| ID | Situation | Expected behavior |
|---|---|---|
| EC-1 | A product on a line is archived later | The existing line stays visible |
| EC-2 | The user cannot open the Catalog page | A clear message is shown, not a blank page |
| EC-3 | Quantity is 0 | Accepted |
| EC-4 | Quantity has decimals | Accepted |
| EC-5 | Task has no lines | The tab shows an empty list ready for adding |

---

## 📋 Requirements

### Functional Requirements

| ID | Requirement | Traces to |
|---|---|---|
| FR-001 | The task MUST have a "Product" tab listing the contract's product lines. | US1 |
| FR-002 | Each line MUST show the product name, quantity and unit, and nothing else. | US1 |
| FR-003 | The unit MUST always be the product's own unit of measure; users cannot type a different one per line. | US1 |
| FR-004 | Quantity MUST accept 0 and positive decimals and MUST refuse negative values; a new line MUST start at 1. | US1.AS2, US1.AS4, EC-3, EC-4 |
| FR-005 | Only goods products that are not archived MUST be selectable on a line. | US1 |
| FR-006 | Internal users MUST be able to add, read, change and remove lines; portal users MUST have no access. Access follows the line's own model access only, not the task's permissions. | US1, US3 |
| FR-007 | The system MUST keep saved lines on the task. | US1.AS3 |
| FR-008 | The system MUST NOT restrict the same product appearing on several lines. | US1.AS5 |
| FR-009 | Each line MUST have an open control (a button on the row) that opens that product's Catalog page, and Back MUST return to the task. | US2 |
| FR-010 | Any internal user MUST be able to click a line's open control. | US3 |
| FR-011 | Lines whose product is later archived MUST remain visible. | EC-1 |
| FR-012 | If the Catalog page cannot be opened by the user, the system MUST show a clear message. | EC-2 |
| FR-013 | The list MUST be independent of "Finish Goods" and MUST NOT create or change manufacturing orders. | Scope |

### Non-Functional Requirements

| ID | Category | Requirement |
|---|---|---|
| NFR-001 | Privacy | Opening a product from a line MUST NOT reveal cost or supplier data to anyone not already allowed to see it in the Catalog. |

### Key Entities

| Entity | What it represents | Key information / relationships |
|---|---|---|
| Task (contract) | A contract tracked as a project task | Has zero or more product lines |
| Product line | One product the contract covers | Product, quantity, unit (from the product); belongs to one task |
| Product | A goods item in the Catalog | Name, unit of measure; has a Catalog page |

---

## 🎯 Success Criteria

| ID | Outcome | Target / how measured |
|---|---|---|
| SC-001 | A user adds a product line and sees it on the task | In under 30 seconds |
| SC-002 | Reaching a product's Catalog page from a line | One click |
| SC-004 | Lines that remain after saving and reopening a task | 100% of saved lines |

---

## 🔗 Dependencies

- **Hard (blocks delivery):** The product Catalog (feature 012) as the page each line opens.
- **Soft (affects completeness):** None.

---

## 📝 Assumptions

- The unit is the product's own unit of measure, shown with the quantity.
- A new line starts at quantity 1.
- The Product tab appears on every task the user can open.
- Lines appear only on the task page, not in reports or emails.
- Product line security is the plain model access only: every internal user may read, add, change and remove lines; portal users have none. Tying lines to the task's read/edit permissions is explicitly out of scope (user decision: keep it simple).
- Catalog access rules apply unchanged; users without Catalog access get the message in FR-012.
