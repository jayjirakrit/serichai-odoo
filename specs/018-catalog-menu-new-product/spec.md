# Feature Specification: Catalog Menu, New Product Button and Zero-Price Hiding

| Feature Branch | Created | Status | Owner |
|---|---|---|---|
| `018-catalog-menu-new-product` | 2026-12-14 | Closed: implemented (34 tests pass on serichai-test-012); browser walkthrough not run, see tasks.md T016. After the build the child "Catalog" menu was removed: the Catalog app menu opens the catalog and its only child is Products | Serichai Group, Product Catalog |

**Input**: User description: "Catalog menu with a Products entry, a New button for product managers, and hiding of a zero sales price" (see the confirmed intent brief in this folder).

---

## 💼 Business Context *(mandatory)*

### Current State

Staff browse products in the **Catalog** (cards, list and a full product page). The Catalog has no way to add a product, and it offers no link to the usual product list that colleagues with product access use. Products that have no sales price yet are shown with a price of "0.00".

### Problem / Opportunity

- Staff must leave the Catalog and look elsewhere to reach the usual product list.
- A product manager cannot add a product from where they are already working.
- A price of "0.00" on a product that simply has no price yet looks like an error or a free item.

### Desired Outcome

The Catalog menu becomes one place to browse, add and manage products. Product managers can start a new product from the Catalog. Products without a sales price show a clean, blank price area instead of "0.00".

---

## 📈 Business Value

### Before / After

| Situation | Before | After |
|---|---|---|
| Reaching the usual product list | Separate menu, outside the Catalog | A **Products** entry under the Catalog menu, for every employee |
| Adding a product | Not possible from the Catalog | A **New** button in the Catalog for product managers |
| Product with sales price 0 | Shows "0.00", which looks like an error | Shows no price on Catalog cards, list and product-page header |

---

## 📐 Scope *(mandatory)*

### In Scope

- Two entries under the top-level Catalog menu: **Catalog** (the current cards and list) and **Products** (the original product list, unchanged).
- A **New** button in the Catalog for product managers, opening the original new-product form.
- Hiding a sales price of 0 on Catalog cards, the Catalog list and the header of the Catalog product page.

### Out of Scope

- Changes to the Sales and Purchase tabs of the product page.
- Changes to the standard product list or the standard product form.
- New permissions or roles.
- Hiding cost, tax-included price or margin.

---

## 👤 User Stories & Acceptance Scenarios *(mandatory)*

### US1: Reach the original product list from the Catalog menu · 🔴 P1

**As an** employee, **I want** a **Products** entry next to **Catalog** **so that** I reach the usual product list from the same menu.

**Why P1**: It restructures the menu that the other stories build on, and it grants nothing new: what an employee can see or change in the standard list is decided by the existing standard rules.

**Independent test**: Open the Catalog menu as an ordinary employee and as a product manager; compare the entries and open **Products**.

| ID | Given | When | Then |
|---|---|---|---|
| US1.AS1 | Any employee | They open the Catalog menu | They see two entries: **Catalog** and **Products** |
| US1.AS2 | The same employee | They choose **Products** | The original product list opens, identical to the standard product screen |
| US1.AS3 | An ordinary employee (no product-management rights) | They open **Products** | They see the standard list and cannot add, change or delete anything beyond what the standard rules allow them |

---

### US2: Add a product from the Catalog · 🟠 P2

**As a** product manager, **I want** a **New** button in the Catalog **so that** I can add a product without leaving my browsing context.

**Why P2**: It removes a detour for managers; the menu change in US1 is not required for it.

**Independent test**: Open the Catalog as a product manager and as a non-manager; check for the button and use it once.

| ID | Given | When | Then |
|---|---|---|---|
| US2.AS1 | A product manager in the Catalog | They look at the Catalog | A **New** button is visible |
| US2.AS2 | The same manager | They click **New** | The original new-product form opens |
| US2.AS3 | The manager has filled in and saved the new product | The save completes | They stay in the standard product form |
| US2.AS4 | An employee who is not a product manager | They browse the Catalog | No **New** button is shown |

---

### US3: No "0.00" price on products without a price · 🟠 P2

**As an** employee browsing the Catalog, **I want** products without a sales price to show no price **so that** I am not misled by "0.00".

**Why P2**: A visible polish fix for everyone, independent of the other stories.

**Independent test**: View one product with sales price 0 and one with a price above 0 in the cards, the list and the product-page header.

| ID | Given | When | Then |
|---|---|---|---|
| US3.AS1 | A product with sales price 0 | It appears as a Catalog card | No price is shown, not even "0.00" |
| US3.AS2 | The same product | It appears in the Catalog list | The price cell is blank |
| US3.AS3 | The same product | The user opens its Catalog product page | The header shows no price |
| US3.AS4 | The same product | The user opens the Sales and Purchase tabs | Prices there are shown as today, including 0 |
| US3.AS5 | A product with a sales price above 0 | It appears on cards, list and page header | The price is displayed as before |

---

## ⚠️ Edge Cases *(mandatory)*

| ID | Situation | Expected behavior |
|---|---|---|
| EC-1 | An ordinary employee without product-management rights | The **Products** entry is still shown; inside it the standard rules decide what the employee sees and may change; the Catalog works as today |
| EC-2 | A product has no price yet, or is deliberately free | Both show a blank price in the Catalog (accepted) |
| EC-3 | A product has no price | The empty price area does not break the alignment of cards or list rows |
| EC-4 | A user who is not a product manager reaches the Catalog | No **New** button; the Catalog is otherwise unchanged |

---

## 📋 Requirements *(mandatory)*

### Functional Requirements

| ID | Requirement | Traces to |
|---|---|---|
| FR-001 | The Catalog menu MUST offer two entries: **Catalog** (current cards and list) and **Products**. | US1 |
| FR-002 | **Products** MUST show the original product list exactly as in the standard product screen. | US1.AS2 |
| FR-003 | **Products** MUST be visible to every internal employee, with no extra permission; what the user sees and may change inside it MUST be exactly what the standard product screen allows that user. | US1.AS3, EC-1 |
| FR-004 | The **New** button MUST be visible only to product managers. | US2.AS1, US2.AS4, EC-4 |
| FR-005 | **New** MUST open the original standard new-product form, and after saving the user MUST stay in that form. | US2.AS2, US2.AS3 |
| FR-006 | A product with a sales price of 0 MUST show no price (blank, no replacement text) on Catalog cards, the Catalog list and the Catalog product-page header. | US3.AS1-AS3, EC-2 |
| FR-007 | The Sales and Purchase tabs of the product page MUST keep showing prices, including 0. | US3.AS4 |
| FR-008 | A product with a sales price above 0 MUST be displayed as before. | US3.AS5 |
| FR-009 | A blank price area MUST NOT break the alignment of cards or list rows. | EC-3 |
| FR-010 | No new permission is introduced; cost, tax-included price and margin display is unchanged. | US1, US2 |

### Key Entities *(include if the feature involves data)*

| Entity | What it represents | Key information / relationships |
|---|---|---|
| Product | An item sold or purchased by the company | Name, reference, sales price (possibly 0 = none yet); same data as today |

---

## 🎯 Success Criteria *(mandatory)*

| ID | Outcome | Target / how measured |
|---|---|---|
| SC-001 | Zero-price products show no price on cards, list and page header | 100% hidden; 0% show "0.00" there, checked on a sample including zero and non-zero products |
| SC-002 | A product manager can start adding a product from the Catalog | In two clicks or fewer (open Catalog, click **New**) |
| SC-003 | Non-managers see no **New** button | 100% of non-manager users checked |
| SC-004 | Everyone who opens **Products** gets exactly the standard list | 100% match with the standard product screen; no employee gains a right they lack today |

---

## 🔒 Constraints *(optional)*

- **Products** is shown to every employee and **New** only to product managers; no permission is granted or widened: the standard rules keep deciding what each person may see and change.

---

## 📝 Assumptions *(mandatory)*

- Menu labels are "Catalog" and "Products", as the requester worded them.
- "Hide" means blank, not a replacement text; only the sales price is affected.
- A product with no price yet and a deliberately free product are indistinguishable in the Catalog; this is accepted.
- After saving a product created via **New**, the user stays in the standard form (confirmed with the requester).
