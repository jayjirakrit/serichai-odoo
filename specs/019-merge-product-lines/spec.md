# Feature Specification: Merge Task Product Lines into the Product Catalog

| Feature Branch | Created | Status | Owner |
|---|---|---|---|
| `019-merge-product-lines` | 2026-12-16 | Draft | Serichai Group, Project team |

**Input**: User description: "Merge the task Products tab (feature 017) into the Product Catalog so one small separate module disappears." Source: `intent.md` (Confirmed, no open questions).

> **How to read this spec.** Business context and scope come first, then user stories with
> their acceptance scenarios, then the requirements and how success is measured. Everything is
> written in business language.

---

## 💼 Business Context

### Current State

Tasks have a "Products" tab (feature 017, `specs/017-task-product-lines/`) that lists the products a contract covers, with quantity and unit, and opens each product's Catalog page. This tab is delivered as its own very small package, separate from the Product Catalog it opens.

### Problem / Opportunity

Keeping a tiny separate package just for the Products tab adds maintenance and installation overhead.

### Desired Outcome

Everything about products lives in one place (the Product Catalog) and the separate package is gone. Users notice no difference in the Products tab or anywhere else.

---

## 📈 Business Value

### Before / After

| Situation | Before | After |
|---|---|---|
| Packages to maintain and install | Products tab in its own package plus the Catalog | One package (the Catalog) provides both; one fewer custom package overall |
| Users' Products tab | Works as in feature 017 | Identical |

### Why Now *(optional)*

Feature 017 is closed and stable, so consolidating now avoids carrying two packages forward.

---

## 📐 Scope

### In Scope

- Move the task Products tab into the Product Catalog; remove the old separate package completely (no stub left behind).
- Keep spec 017 as the historical record; this spec points back to it.
- Update the project documentation to reflect the new arrangement.

### Out of Scope

- Any change to the behavior, labels or permissions of the Products tab.
- Any change to any other part of the system.

---

## 👤 User Stories & Acceptance Scenarios

### US1: Products tab unchanged after the merge · 🔴 P1

**As an** internal user, **I want** the Products tab on tasks to work exactly as before **so that** my work is not disturbed by a behind-the-scenes cleanup.

**Why P1**: The merge must be invisible to users; any change in behavior would be a regression.

**Independent test**: Open a task after the merge and check the Products tab against the feature 017 rules: add, change and remove a line, and open a product's Catalog page.

| ID | Given | When | Then |
|---|---|---|---|
| US1.AS1 | The merge is complete | A user opens a task | The Products tab appears with the same labels, position and behavior as in feature 017 |
| US1.AS2 | The Products tab is open | An internal user adds, changes, removes a line, or opens a product's Catalog page | It works as in feature 017 |
| US1.AS3 | A portal user | They try to reach product lines | Access is refused, as before |

---

### US2: One package provides the Products tab on any installation · 🟠 P2

**As an** administrator, **I want** the Catalog alone to provide the Products tab **so that** installation and upkeep are simpler.

**Why P2**: A maintenance benefit; users do not see it directly, and it depends on the tab already working (US1).

**Independent test**: Install the Catalog on a fresh system and on one without the Project app; confirm the Products tab is available and the old package is not present.

| ID | Given | When | Then |
|---|---|---|---|
| US2.AS1 | A fresh system | Only the Catalog is installed | The Products tab is available on tasks |
| US2.AS2 | A system without the Project app | The Catalog is installed | The Project app is installed with it |
| US2.AS3 | A system without the Manufacturing app | The Catalog is installed | It installs and works without Manufacturing |
| US2.AS4 | A system after the merge | The administrator lists installed and available packages | The old Products-tab package is neither installed nor available |

---

## ⚠️ Edge Cases

| ID | Situation | Expected behavior |
|---|---|---|
| EC-1 | The system has no Project app | The Project app is installed as a requirement of the Catalog |
| EC-2 | The Catalog is installed or upgraded on a system where the old package was never installed (the production situation) | It succeeds and the Catalog provides the Products tab |

---

## 📋 Requirements

### Functional Requirements

| ID | Requirement | Traces to |
|---|---|---|
| FR-001 | The Products tab MUST behave exactly as specified in feature 017 (its rules, permissions and on-screen labels), now provided by the Product Catalog. | US1 |
| FR-002 | The Product Catalog MUST require the Project app and MUST NOT require Manufacturing. | US2, EC-1 |
| FR-003 | After the merge the old package MUST NOT exist in the code or be installed, and no stub is kept. | US2.AS4 |
| FR-004 | Installing the Catalog alone on a fresh system MUST provide the Products tab. | US2.AS1, EC-2 |
| FR-005 | All other existing behavior MUST be unchanged. | US1 |
| FR-006 | Spec 017 MUST be kept as the record of the original feature and this spec MUST refer back to it. | Scope |
| FR-007 | The project documentation MUST be updated to reflect the Catalog now holding the product lines. | Scope |

### Non-Functional Requirements

| ID | Category | Requirement |
|---|---|---|
| NFR-001 | Security | Product-line access MUST remain as in feature 017: internal users full access, portal users none; opening a product from a line MUST NOT reveal cost or supplier data to anyone not already allowed to see it. |

### Key Entities

| Entity | What it represents | Key information / relationships |
|---|---|---|
| Product line | One product a contract (task) covers | Product, quantity, unit; belongs to one task; unchanged from feature 017 |
| Product Catalog | The package that now provides the Products tab | Requires Project; not Manufacturing |

---

## 🎯 Success Criteria

| ID | Outcome | Target / how measured |
|---|---|---|
| SC-001 | Users' view of the Products tab | No observable difference before and after the merge |
| SC-002 | Number of custom packages | Drops by one |
| SC-003 | Other behavior | No observable change anywhere else in the system |
| SC-004 | Existing Products tab checks | The checks that already exist for the Products tab (feature 017) carry over unchanged and all pass after the merge; no new checks are created |

---

## 🔒 Constraints

- Products tab labels, permissions and behavior must not change (feature 017 is the reference).

## 🔗 Dependencies

- **Hard (blocks delivery):** The Project app (now required by the Catalog); feature 017 as the behavior reference.
- **Soft (affects completeness):** None.

## 🚨 Risks

| Risk | Probability | Impact | Mitigation |
|---|---|---|---|
| The Catalog can no longer be installed without Project, affecting systems that lack it | Low | Low | Accepted by decision; Project is installed automatically |

---

## 📝 Assumptions

- The Product Catalog is the chosen home (user's decision); it simply requires Project, with no optional or conditional loading.
- The Catalog may now hold the product lines, the task tab and their access rights.
- No other part of the system is changed by this feature.
- The old Products-tab package was never installed or used in production, so there is no existing product-line data to carry over and no upgrade path to protect. Development databases that have it are reset or have it uninstalled as a routine step, not a feature requirement.
- This feature creates no new checks of its own. The checks that already exist for the Products tab (from feature 017) are reused and move with the feature, unchanged.

<details>
<summary>👥 Stakeholders (optional)</summary>

| Role | Name / Team | Interest |
|---|---|---|
| Primary users | Internal users working on contract tasks | Products tab unchanged |
| Administrator | System administrator | Simple installation, fewer packages |
| Decision maker | Serichai Group, Project team | Approves the merge |

</details>
