# Tasks: Merge Task Product Lines into the Product Catalog

**Input**: `specs/019-merge-product-lines/` (plan.md, spec.md, research.md, data-model.md, design.md, test-design.md, quickstart.md, contracts/no-contract-changes.md)

**Prerequisites**: plan.md, spec.md

**Tests**: NO new tests (user decision, overrides the usual rule). The existing Products tab tests move unchanged. Only move-test and gate-run tasks exist.

**Area**: all code tasks are `backend` (`serichai-odoo/`). No `frontend` task (no `static/` change). `serichai_project_mo` and every other addon are not touched.

**Paths**: relative to `/home/odoo/serichai-odoo/serichai-odoo/` unless stated. `OLD` = `serichai_project_product`, `NEW` = `serichai_product_catalog`.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can run in parallel (different files, no dependency on an incomplete task)
- **[Story]**: US1 (Products tab unchanged, P1), US2 (Catalog alone provides the tab, P2)

---

## Phase 1: Setup (development databases only)

**Purpose**: the old module must be uninstalled on dev databases BEFORE its directory is deleted (research R2). Production never had it.

- [X] T001 Uninstall `serichai_project_product` on the test database `serichai-test-012` while `serichai_project_product/` still exists on disk: `cd /home/odoo/serichai-odoo/odoo && ../.venv/bin/python3 odoo-bin shell --addons-path=addons,../muk_web_theme,../serichai-odoo -d serichai-test-012` then `env['ir.module.module'].search([('name','=','serichai_project_product')]).button_immediate_uninstall()`. Verify state is `uninstalled` with `psql -d serichai-test-012 -Atc "select state from ir_module_module where name='serichai_project_product'"`. This drops its table (0 lines there).
- [X] T002 Same uninstall on the dev database `serichai-db` (it holds 2 dev product lines that are accepted as lost per research R2). Ask the user to confirm right before running, because it deletes data from that database.

---

## Phase 2: Foundational (blocks both stories)

- [X] T003 Edit `serichai_product_catalog/__manifest__.py` (FR-002, FR-004): `'depends': ['product', 'purchase', 'project']` (drop the redundant `account`, `purchase` pulls it in; add `project`; no `mrp`); `'data'` becomes `['security/ir.model.access.csv', 'views/product_template_views.xml', 'views/project_task_views.xml']` (ACL first). Leave `version` at `19.0.1.3.0`. See design.md §4.1 manifest snippet.

**Checkpoint**: manifest ready; files below can now be added.

---

## Phase 3: User Story 1 - Products tab unchanged after the merge (Priority: P1) 🎯 MVP

**Goal**: the Products tab on the task form, its model, access rights, labels and tests work exactly as in feature 017, now provided by the Catalog.

**Independent Test**: run the gate in T009; open a task and use the Products tab as in quickstart "Verify".

- [X] T004 [P] [US1] Move the model files with content unchanged: copy `serichai_project_product/models/project_task_product_line.py` and `serichai_project_product/models/project_task.py` to `serichai_product_catalog/models/`; in `serichai_product_catalog/models/__init__.py` add `from . import project_task_product_line` then `from . import project_task` (line model first; keep existing imports). `action_open_catalog` keeps `serichai_product_catalog.product_catalog_view_form`. (FR-001, FR-005)
- [X] T005 [P] [US1] Create `serichai_product_catalog/security/ir.model.access.csv` as a byte copy of `serichai_project_product/security/ir.model.access.csv` (one row `access_project_task_product_line_user`, `base.group_user`, 1,1,1,1; portal none). The directory `serichai_product_catalog/security/` does not exist yet. (NFR-001)
- [X] T006 [P] [US1] Copy `serichai_project_product/views/project_task_views.xml` byte for byte to `serichai_product_catalog/views/project_task_views.xml` (xml id `project_task_view_form`, xpath `//page[@name='description_page']` `position="after"` on `project.view_task_form2`, page `name="product_line_page"`). (FR-001)
- [X] T007 [P] [US1] Merge the translations from `serichai_project_product/i18n/th.po` into `serichai_product_catalog/i18n/th.po` and `serichai_product_catalog/i18n/serichai_product_catalog.pot`: replace the module prefix `serichai_project_product` with `serichai_product_catalog` (including `code:addons/...` paths); add the 9 entries that are new; for the already present `Product` and `Products` entries append only the new `#:` location lines (no duplicate `msgid`; Thai text unchanged). See design.md §4.1 i18n. (FR-001)
- [X] T008 [P] [US1] Move the existing tests unchanged: copy `serichai_project_product/tests/test_product_line.py` byte for byte to `serichai_product_catalog/tests/test_product_line.py` and add `from . import test_product_line` to `serichai_product_catalog/tests/__init__.py`. Write no new test. (SC-004)
- [X] T008b [US1] Remove the two existing Catalog tests whose rule no longer holds after the merge (user decision at implementation): `test_module_defines_no_new_permission` (TC-005) in `serichai_product_catalog/tests/test_catalog_access.py` and `test_standard_product_views_untouched` in `serichai_product_catalog/tests/test_product_catalog.py`. Delete only those two methods (and any import/constant used by nothing else afterwards); add no test. Record as a deviation: the Catalog now owns an ACL row and an inherited task-form view.
- [X] T009 [US1] Gate on the test DB (needs T001, T003 to T008): `cd /home/odoo/serichai-odoo/odoo && ../.venv/bin/python3 odoo-bin --addons-path=addons,../muk_web_theme,../serichai-odoo -d serichai-test-012 -u serichai_product_catalog --test-enable --test-tags /serichai_product_catalog --stop-after-init`. Expect the 11 moved tests plus the 3 existing Catalog test files to pass and no module warning. Fix only the moved code if something fails (do not edit the tests' assertions). (SC-001, SC-004)

**Checkpoint**: US1 complete; the Products tab works from the Catalog.

---

## Phase 4: User Story 2 - One package provides the Products tab on any installation (Priority: P2)

**Goal**: the Catalog alone gives the Products tab (requires Project, not Manufacturing) and the old package no longer exists.

**Independent Test**: install the Catalog on a fresh database and see the tab; the old package is absent from the code and the Apps list.

- [X] T010 [US2] Delete the whole directory `serichai_project_product/` including `__pycache__` (FR-003, SC-002; no stub). Only after T009 passes and T004 to T008 are done (T001 first, so dev DBs do not keep conflicting records).
- [X] T011 [US2] Fresh install check: create a new database `serichai-test-019` (`createdb serichai-test-019`), then `cd /home/odoo/serichai-odoo/odoo && ../.venv/bin/python3 odoo-bin --addons-path=addons,../muk_web_theme,../serichai-odoo -d serichai-test-019 -i serichai_product_catalog --test-enable --test-tags /serichai_product_catalog --stop-after-init`. Expect `project` installed with it, `mrp` not installed, Accounting installed (via Purchase), tests pass. Check with `psql -d serichai-test-019 -Atc "select name,state from ir_module_module where name in ('project','mrp','account') order by 1"`. Drop `serichai-test-019` afterwards. (FR-002, FR-004, US2.AS1 to AS3)
- [X] T012 [US2] Re-run the T009 gate on `serichai-test-012` after the deletion and confirm the old module is not installed: `psql -d serichai-test-012 -Atc "select state from ir_module_module where name='serichai_project_product'"` returns `uninstalled` or no row, and the Apps list shows no "Serichai Project Products". (FR-003, US2.AS4, EC-2)

**Checkpoint**: US1 and US2 both work.

---

## Phase 5: Polish & Cross-Cutting

- [X] T013 Update `/home/odoo/serichai-odoo/CLAUDE.md` (FR-007): (a) in the **serichai_product_catalog** section: change "Depends on `product`, `account` and `purchase`" to "`product`, `purchase` and `project`"; remove the phrase "No new model, field, group or ACL"; add a bullet that it holds the **Products** tab on tasks (model `project.task.product.line`, ACL `base.group_user` full CRUD / portal none, no guard or record rule, row button `action_open_catalog`, not copied on task duplicate, independent of Finish Goods/MOs), tests `tests/test_product_line.py`, and a pointer to `serichai-odoo/specs/017-task-product-lines/` and `019-merge-product-lines/`; (b) delete the whole **serichai_project_product** section; (c) remove the stale `tests/test_product_line_{model,security,open,view}.py` mention (the real file is the single `test_product_line.py`); (d) leave the `serichai_project_mo` section and every other section untouched.
- [X] T014 Confirm `serichai-odoo/specs/017-task-product-lines/` is unchanged (FR-006) and that no file outside `serichai_product_catalog/`, `serichai_project_product/` (deleted), `CLAUDE.md` and `specs/019-merge-product-lines/` was modified; confirm `serichai_project_mo` is untouched.
- [ ] T015 Walk through quickstart.md "Verify" on a dev database: tab Products right after Description, add a line (quantity defaults to 1, unit shown), arrow button opens the Catalog product page, Thai labels show, portal user has no access. Report the result honestly (browser step may need the user).

---

## Dependencies & Execution Order

- Phase 1 (T001, T002) before T010; T001 before T009. T002 only with the user's confirmation, can run any time before T010.
- T003 before T009. T004 to T008 are independent files ([P]); T008b follows T008; all precede T009.
- US2 starts after US1's gate (T009): T010 then T011 and T012 (T011 and T012 are independent of each other).
- T013 to T015 last. T013 can run in parallel with US2 (different file) once the structure is decided.

```text
T001 ─┐
T003 ─┼─ T004/T005/T006/T007/T008 [P] ─ T009 ─ T010 ─ T011 [P]
      │                                              └─ T012 [P] ─ T013 ─ T014 ─ T015
```

## Parallel Example (US1)

T004, T005, T006, T007, T008 touch different files and can be done together; T009 then validates all of them.

## Implementation Strategy

- **MVP**: Phases 1 to 3 (US1): the Catalog provides the tab, the moved tests pass. Do not delete the old directory yet (T010) until T009 passes.
- **Then** US2 (delete old directory, fresh-install check), then docs.
- Commit tags per Odoo guidelines: `[MOV]` for moves, `[REM]` for the old directory, `[IMP]` manifest, `[DOCS]` CLAUDE.md, module names in headers. Do not commit unless asked; `serichai-odoo/` is its own git repo, `CLAUDE.md` lives in the top-level non-git directory.

## Notes

- No migration, no version bump, no new tests, no change to `serichai_project_mo`.
- Format check: every task has checkbox, ID, `[P]` where parallel, `[US]` label only in story phases, and file paths.
