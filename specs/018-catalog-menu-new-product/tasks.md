# Tasks: Catalog Menu, New Product Button and Zero-Price Hiding

**Input**: `specs/018-catalog-menu-new-product/` (spec.md, plan.md, design.md, test-design.md, contracts/catalog-menu-ui.md, research.md, quickstart.md)
**Prerequisites**: plan.md, spec.md (both approved)

**Tests**: mandatory. One test task per test file of test-design.md §4, placed before the implementation it covers. Business-logic tests only; display and wiring checks are in the quickstart walkthrough (Phase 6).

**Format**: `- [ ] T### [P?] [US?] Description with file path` · `[P]` = different file, no dependency on an unfinished task.

**Area routing**: every task below is area `backend` (module `serichai-odoo/serichai_product_catalog/`). Area `frontend` has no task: no `static/`, JavaScript or SCSS change.

**Gate command** (from CLAUDE.md, run from `odoo/`):
`../.venv/bin/python3 odoo-bin --addons-path=addons,../muk_web_theme,../serichai-odoo -d serichai-test-012 -u serichai_product_catalog --test-enable --test-tags /serichai_product_catalog --stop-after-init`

## Phase 1: Setup

- [X] T001 Bump `version` from `19.0.1.2.0` to `19.0.1.3.0` in `serichai-odoo/serichai_product_catalog/__manifest__.py`; leave `depends` unchanged (`product`, `account`, `purchase`; no `sale`). Covers: TC-030.
- [X] T002 [P] Register the two new test modules in `serichai-odoo/serichai_product_catalog/tests/__init__.py` (`test_catalog_access`, `test_catalog_new_product`) once their files exist (create empty `TransactionCase` stubs first if needed so the import works).

## Phase 2: Foundational

No blocking prerequisite beyond Phase 1 (no model, field, group or ACL is added; FR-010).

## Phase 3: User Story 1 - Products entry under Catalog (Priority: P1) 🎯 MVP

**Goal**: the Catalog menu has two children, Catalog and Products (the product module's standard Products screen), visible to all internal users, granting no new right.

**Independent Test**: as a plain internal user the Products menu is visible and read-only in effect; a portal user sees neither; the 012 suite still passes.

### Tests for US1 (write first; must fail before implementation)

- [X] T003 [P] [US1] Create `serichai-odoo/serichai_product_catalog/tests/test_catalog_access.py` with `@tagged('post_install', '-at_install')` class and cases TC-001 (every internal user, incl. purchase user and product manager, sees the Products menu), TC-002 (portal user sees neither parent nor Products), TC-003 (plain user can search the standard Products action domain but `create`/`write`/`unlink` raise `AccessError`), TC-004 (Catalog action domain still works for the plain user), TC-005 (module defines no `res.groups`, `ir.model.access` or `ir.rule` records). Follow design.md §4.3 and test-design.md §5.1. Verify: tests exist and fail before implementation (TC-001, TC-002 fail until the Products menu exists; TC-003..TC-005 are guards).
- [X] T004 [US1] Edit `serichai-odoo/serichai_product_catalog/tests/test_product_catalog.py` (around lines 82 and 292-296): assert the catalog action on the new child menu `product_catalog_menu_catalog`, keep the parent `base.group_user` assertion, keep the parent action not equal to the standard action. Covers: TC-030, TC-031. Verify: tests exist and fail before implementation.

### Implementation for US1

- [X] T005 [US1] In `serichai-odoo/serichai_product_catalog/views/product_template_views.xml` (menus, bottom of file, design.md §4.1): turn `product_catalog_menu` into an action-less parent (keep id, sequence 25, icon, `groups="base.group_user"`), add an `ir.ui.menu` record `product_catalog_menu` with `action` = False so `-u` clears the stored action, add child `product_catalog_menu_catalog` ("Catalog", sequence 1, action `product_catalog_action`) and child `product_catalog_menu_products` ("Products", sequence 2, action `product.product_template_action`, `groups="base.group_user"`). Makes T003/T004 pass. Covers: FR-001, FR-002, FR-003, FR-010.
- [X] T006 [P] [US1] Add the "Products" menu name (msgstr "สินค้า") and the `product_catalog_menu_catalog` reference to the existing "Catalog" entry in `serichai-odoo/serichai_product_catalog/i18n/th.po` and `serichai-odoo/serichai_product_catalog/i18n/serichai_product_catalog.pot`.

**Checkpoint**: US1 delivered and testable alone (MVP).

## Phase 4: User Story 2 - New product button (Priority: P2)

**Goal**: product managers get a New button in the Catalog cards and list that opens the standard new-product form and stays there after saving; everyone else cannot create.

**Independent Test**: a product manager creates a product through the New path and gets a normal standard product; plain, purchase and stock users cannot create.

### Tests for US2

- [X] T007 [US2] Create `serichai-odoo/serichai_product_catalog/tests/test_catalog_new_product.py` with cases TC-010 (manager creates with the New action's context: active, type `consu`, found by the standard Products action domain), TC-011 (plain, purchase and, when installed, stock users: `has_access('create')` is False and `create` raises `AccessError`, nothing stored), TC-012 (manager can create then write the name). Follow test-design.md §5.2. Verify: tests exist and fail before implementation (TC-010 fails until the New action exists).

### Implementation for US2

- [X] T008 [US2] In `serichai-odoo/serichai_product_catalog/views/product_template_views.xml` add the act_window `product_catalog_action_new_product` next to `product_catalog_action` (name "New Product", `res_model` `product.template`, `view_mode` `form`, `target` `current`, no `view_id`, no domain, no context). Makes T007 pass. Covers: FR-005.
- [X] T009 [US2] In the same file add `<header><button name="serichai_product_catalog.product_catalog_action_new_product" type="action" string="New" display="always" class="btn-primary" groups="product.group_product_manager"/></header>` as first child of both the kanban root (`product_catalog_view_kanban`) and the list root (`product_catalog_view_list`); keep `create="0"` on both roots. Covers: FR-004.
- [X] T010 [P] [US2] Add "New Product" (msgstr "สินค้าใหม่") and the "New" button string to `serichai-odoo/serichai_product_catalog/i18n/th.po` and `serichai-odoo/serichai_product_catalog/i18n/serichai_product_catalog.pot`.

**Checkpoint**: US1 and US2 work independently.

## Phase 5: User Story 3 - No price shown when it is 0 (Priority: P2)

**Goal**: a sales price of 0 is blank on cards, list and the product-page header; non-zero prices, the Sales/Purchase tabs, cost and margin are unchanged.

**Independent Test**: products with price 0 and 25 are read unchanged; cost and margin rules are unchanged; the walkthrough confirms the display.

### Tests for US3

- [X] T011 [US3] Append to `serichai-odoo/serichai_product_catalog/tests/test_catalog_new_product.py` the cases TC-020 (`list_price` 0.0 and 25.0 returned unchanged by `web_read` as plain user; hiding is display-only) and TC-021 (purchase user reads stored cost, cost incl. tax and margin; plain user gets `AccessError` on `catalog_cost_incl_tax` and `catalog_margin`). Depends on T007. Verify: tests exist; these are regression guards that already pass and must keep passing after T012-T014.

### Implementation for US3

- [X] T012 [P] [US3] In `serichai-odoo/serichai_product_catalog/views/product_template_views.xml` kanban footer: wrap the `list_price` field in `<t t-if="record.list_price.raw_value">`; keep the badge block's `ms-auto`. Covers: FR-006, FR-008, FR-009.
- [X] T013 [US3] In the same file list view: add `invisible="not list_price"` to the `list_price` column. Covers: FR-006, FR-009.
- [X] T014 [US3] In the same file form view: add `invisible="not list_price"` to the sidebar header `list_price` field only; do not edit the Sales tab tile or the Purchase tab. Covers: FR-006, FR-007.

(T012-T014 edit one file, so run them in order, not in parallel with T005/T008/T009.)

## Phase 6: Polish & Verification

- [X] T015 Run the gate command above; all tests of `/serichai_product_catalog` pass (TC-001..TC-005, TC-010..TC-012, TC-020, TC-021, TC-030, TC-031).
- [ ] T016 Walk through `specs/018-catalog-menu-new-product/quickstart.md` in a browser as plain user, sales user and product manager: menu shape after `-u` (parent action cleared), Products identical to the standard screen, New visible/hidden in cards and list, stays in the form after save, zero price blank on cards/list/header, Sales-tab tile still shows 0.00, Thai labels, Cost visibility accepted at GATE 2 (research R8). Record the result in the quickstart.
- [X] T017 Update the `serichai_product_catalog` section of `/home/odoo/serichai-odoo/CLAUDE.md`: two menu children (Catalog, Products), New header button for product managers, zero-price rule, tests added.

## Dependencies & Execution Order

- Phase 1 first (T001; T002 after the test files exist).
- US1 (Phase 3) is the MVP; US2 and US3 are independent of US1's behaviour but edit the same view file, so do the view edits sequentially: T005 → T008 → T009 → T012 → T013 → T014.
- Within a story: tests before implementation (T003, T004 before T005; T007 before T008; T011 after T007).
- T006 and T010 (same two i18n files) run after their view tasks and not in parallel with each other.
- Polish after all stories.

### Parallel opportunities

- T003 and T004 (different test files); T002 with T003.
- T006 with test work; T010 with T011.

## Implementation Strategy

1. MVP: Phase 1 + US1 (T001-T006), run the gate, stop and check.
2. Add US2 (T007-T010), then US3 (T011-T014), gate after each.
3. Finish with T015-T017.

## Task summary

17 tasks: Setup 2 (T001-T002), US1 4 (T003-T006), US2 4 (T007-T010), US3 4 (T011-T014), Polish 3 (T015-T017).
