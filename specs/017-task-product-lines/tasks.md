# Tasks: Task Product Lines

**Input**: `serichai-odoo/specs/017-task-product-lines/` (spec.md, plan.md, design.md, test-design.md, data-model.md, research.md, contracts/, quickstart.md)
**Area**: every task is **backend** (root `serichai-odoo/`). The frontend area has no tasks (no JavaScript, SCSS or QWeb).
**Addon path**: `serichai-odoo/serichai_project_product/` (new addon; `P` below stands for this path)
**Tests**: mandatory. One test task per test file in test-design.md §4, written before the code it covers and expected to fail first.
**Gate** (from plan.md; first run needs `-i`): `cd odoo && ../.venv/bin/python3 odoo-bin --addons-path=addons,../muk_web_theme,../serichai-odoo -d serichai-test-012 -i serichai_project_product --test-enable --test-tags /serichai_project_product --stop-after-init`

Format: `- [ ] T### [P?] [US?] description with file path`. `[P]` = can run in parallel (different file, no unfinished dependency).

> **Note:** after review all tests were merged into one file, `P/tests/test_product_line.py` (11 tests, fixture included). T002, T006, T007, T010 and T012 below refer to its sections.

## Phase 1: Setup

- [X] T001 Create the addon skeleton `P/__init__.py` (imports `models`), `P/models/__init__.py` (imports `project_task_product_line`, `project_task`), `P/tests/__init__.py`, and `P/__manifest__.py` exactly as in design.md §4.1 (`depends`: `project`, `product`, `serichai_product_catalog`; `data`: `security/ir.model.access.csv`, `security/project_task_product_line_security.xml`, `views/project_task_views.xml`; license AGPL-3, version 19.0.1.0.0). Create minimal `<odoo/>` placeholders for the two XML data files and a header-only CSV so the module can load.

## Phase 2: Foundational (blocks all user stories)

- [X] T002 Write the shared test fixture `P/tests/common.py`: `ProductLineCommon(TransactionCase)` with `setUpClass` building `self.Line`, a project and `self.task`, `self.goods` (type `consu`, unit Dozens), `self.service` (type `service`), users `self.editor` (`base.group_user` + `project.group_project_user`), `self.viewer` (`base.group_user` only), `self.portal` (`base.group_portal`), per test-design.md §6. Verify: file imports cleanly; no tests in it.
- [X] T003 Create the model scaffold `P/models/project_task_product_line.py` with `project.task.product.line` and **fields only** (constraints and validation come in T008, after the tests): `task_id` (required, index, `ondelete='cascade'`), `product_id` (required, domain `[('type','=','consu')]`), `quantity` (Float, `digits='Product Unit'`, `default=1.0`, required), `product_uom_id` (related `product_id.uom_id`, readonly); `_name`, `_description`, `_order = 'id'`. Data-model field notes verbatim: quantity "`>= 0`, decimals allowed (FR-004)", `product_id` "goods (`type='consu'`), active at set time (FR-005)", `product_uom_id` "not writable (FR-003)". Depends on T001.
- [X] T004 Create `P/models/project_task.py` extending `project.task` with `product_line_ids = One2many('project.task.product.line','task_id', string="Products")` (`copy=False` default; no reference to `finish_goods_ids`, FR-013). Depends on T003.
- [X] T005 [P] Create `P/security/ir.model.access.csv` with `access_project_task_product_line_user` giving `base.group_user` read/write/create/unlink (1,1,1,1); portal gets no line (design.md §4.1). Depends on T001.

**Checkpoint**: addon installs (`-i serichai_project_product`) with the model scaffold.

## Phase 3: User Story 1 — Record products on a contract task (P1) MVP

**Goal**: a user adds, edits and removes product lines (product, quantity, unit) on a task's Product tab, saved lines persist.
**Independent test**: open a task, add lines, save, reopen: lines present with quantity and unit.

### Tests (write first, must fail)

- [X] T006 [P] [US1] Write `P/tests/test_product_line_model.py`: TC-001..TC-017 (`ProductLineCommon`, `@tagged('post_install','-at_install')`, negative-quantity tests under `mute_logger('odoo.sql_db')` and `self.cr.savepoint()`; reference test TC-005 in test-design.md §5.1). Verify: tests exist and fail before implementation.
- [X] T007 [P] [US1] Write `P/tests/test_product_line_view.py`: TC-040..TC-043 (`get_view` arch checks and `Form(task)`; former viewer cases TC-044..TC-046 removed: simplified security). Verify: tests exist and fail before implementation.

### Implementation

- [X] T008 [US1] Make T006 pass: add to `P/models/project_task_product_line.py` `_quantity_non_negative = models.Constraint('CHECK (quantity >= 0)', "Quantity cannot be negative.")` and `@api.constrains('product_id')` re-checking type `consu` and `active` only when `product_id` is written (design.md §4.1), then check TC-001..TC-017 (negative quantity refused on create/write, 0 and 2.5 accepted, same product twice accepted (FR-008), service/archived refused only when `product_id` is written, archived later keeps the line (EC-1), unit follows product, task delete cascades). Depends on T003, T004, T006.
- [X] T009 [US1] Create `P/views/project_task_views.xml`: inherit `project.view_task_form2`, add page `product_line_page` (string "Product") after `description_page` holding `product_line_ids` (`nolabel`) with `<list editable="bottom">` columns `product_id` (domain `[('type','=','consu')]`, options `no_create`, `no_open`), `quantity`, `product_uom_id`, plus the `action_open_catalog` button (`type="object"`, `icon="fa-external-link"`, `title="Open product page"`); no other column (FR-002), no `groups`/`invisible` on the page. Makes TC-040..TC-043 pass. Depends on T004, T007.

**Checkpoint**: US1 works end to end for editors; gate green for TC-001..TC-017 and TC-040..TC-043.

## Phase 4: User Story 2 — Open a product's Catalog page from a line (P2)

**Goal**: one click on the row button opens that product's Catalog page; Back returns to the task.
**Independent test**: click the button on a line; the Catalog form of that product opens.

### Tests (write first, must fail)

- [X] T010 [P] [US2] Write `P/tests/test_product_line_open.py`: TC-030..TC-035 (act_window on `product.template` with `serichai_product_catalog.product_catalog_view_form`; `UserError` "You do not have access to this product's Catalog page." via a test `ir.rule` on `product.template`; no cost data; archived product still opens; no cost fields on the line). Verify: tests exist and fail before implementation.

### Implementation

- [X] T011 [US2] Add `action_open_catalog()` to `P/models/project_task_product_line.py` per design.md §4.1: `ensure_one()`, `product_tmpl_id.has_access('read')` else `UserError`, return act_window (`res_model='product.template'`, `res_id`, `view_mode='form'`, view `serichai_product_catalog.product_catalog_view_form`); no `sudo()`, no cost/supplier key in the action or context (NFR-001). Makes T010 pass. Depends on T008, T010.

**Checkpoint**: US1 and US2 independently pass.

## Phase 5: User Story 3 — Internal users manage lines through plain model access (P2)

**Goal**: internal users add, change, remove and open lines; portal users have no access. Security is the plain model ACL only; lines are NOT tied to the task's permissions (explicitly out of scope, user decision "keep it simple").
**Independent test**: as an internal user create/read/write/unlink a line; as a portal user access is refused.

### Tests

- [X] T012 [P] [US3] Write `P/tests/test_product_line_security.py`: TC-020 (internal user full CRUD) and TC-021 (portal refused with `AccessError`); `with_user`, never `sudo()`.

### Implementation (removed: simplified security)

- [X] T013 [US3] Removed: simplified security. The create/write/unlink guard (incl. `_search`/`_check_access` overrides) was dropped; nothing to implement, the ACL from T005 covers US3. Superseded.
- [X] T014 [P] [US3] Removed: simplified security. The `project_task_product_line_security.xml` read rule was dropped (no file, no manifest entry). Superseded.
- [X] T015 [US3] Removed: simplified security. The `can_edit_product_lines` flag and `readonly` on `product_line_ids` were dropped. Superseded.

**Checkpoint**: all three stories independently pass.

## Phase 6: Polish and cross-cutting

- [X] T016 [P] Generate `P/i18n/th.po` (Thai) for "Product", "Products", "Quantity", "Unit", "Open product page" and the error messages ("Quantity cannot be negative.", the goods error, the Catalog access message). Depends on T009.
- [X] T017 [P] Add an addon paragraph for `serichai_project_product` to `/home/odoo/serichai-odoo/CLAUDE.md` (what it adds, ACL only (no guard, rule or overrides), row button, no JavaScript, gate command, spec reference `serichai-odoo/specs/017-task-product-lines/`). Depends on T009.
- [X] T018 Run the full gate on `serichai-test-012` (command above, `-i` first run, then `-u`) and confirm all tests pass (11 tests covering the 29 TCs); fix any failure in the owning file. Depends on T016.
- [ ] T019 Walk through `serichai-odoo/specs/017-task-product-lines/quickstart.md` in the browser (internal user): add/edit/remove lines, Catalog button and Back, archived product, tab position after Description (covers US2.AS2, SC-001, SC-002, and untested items in test-design.md §7). Depends on T018.

## Dependencies and order

- Phase 1 → Phase 2 → US1 → US2 → US3 → Polish. US2 and US3 only share `P/models/project_task_product_line.py` with US1, so run them after T008.
- Within a story: test task first (it must fail), then the implementation tasks that depend on it.
- Same-file serial chains: `P/models/project_task_product_line.py` (T003 → T008 → T011), `P/views/project_task_views.xml` (T009), `P/models/project_task.py` (T004).

## Parallel examples

- After T001: T002 and T005 together.
- US1 tests: T006 and T007 together.
- Tests of all stories can be written together once T002 exists: T006, T007, T010, T012.
- Polish: T016 and T017 together.

## Implementation strategy

- **MVP**: Phases 1-3 (US1): working Product tab with lines, quantity, unit and validation.
- **Increment 2**: US2 (Catalog open button). **Increment 3**: US3 (ACL-only security, no code beyond T005).
- Security is the plain ACL from T005: any internal user may edit lines (lines are not tied to the task's permissions, out of scope).

## Counts

- Total 19 tasks: Setup 1, Foundational 4, US1 4, US2 2, US3 4 (T013-T015 superseded), Polish 4.
- Test tasks: T006, T007, T010, T012 (one per test file; 11 tests covering 29 TCs).
