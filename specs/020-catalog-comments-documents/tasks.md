---
description: "Task list for 020 Catalog Documents, Change Log and Mobile Product Page"
---

# Tasks: Catalog Documents, Change Log and Mobile Product Page

> **Amended after Gate 3 (CR-1..CR-5, spec.md).** T001-T013 record the first build and are kept as history; where a task's outcome changed, a note says so. Phase 8 lists what was done after review. T014/T015 stay open.

**Input**: Design documents from `serichai-odoo/specs/020-catalog-comments-documents/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, design.md, test-design.md, quickstart.md

**Tests**: Mandatory (business logic only, backend Python; UI checked by the quickstart walkthrough per user decision). Each test task comes before the implementation it covers and must fail first.

**Organization**: Tasks are grouped by user story. Paths are repo-relative. `serichai-odoo/serichai_product_catalog/` is abbreviated as `CAT/` in descriptions only where the full path is given once per task.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: US1..US4 from spec.md
- Areas: `backend` = `serichai-odoo/**` except `static/**`; `frontend` = `serichai-odoo/**/static/**`

## Constraints for every task

- Never edit `odoo/` or `muk_web_theme/`. Do not inherit or override `product.document` or `ir.attachment` (Gate 2).
- No JavaScript. No chatter on the catalog form (FR-010). SCSS only Bootstrap CSS variables (no hex/rgb, no `.text-primary`), classes prefixed `o_serichai_product_catalog_`.
- Test gate: `cd odoo && ../.venv/bin/python3 odoo-bin --addons-path=addons,../muk_web_theme,../serichai-odoo -d serichai-test-012 -u serichai_product_catalog --test-enable --stop-after-init --test-tags /serichai_product_catalog`

---

## Phase 1: Setup

**Purpose**: Branch and module version

- [X] T001 Check out branch `020-catalog-comments-documents` in the `serichai-odoo/` git repo (currently on `main`; design.md §6). No file change.
- [X] T002 Bump `'version'` from `'19.0.1.3.0'` to `'19.0.1.4.0'` in `serichai-odoo/serichai_product_catalog/__manifest__.py`. No `depends`/`data`/`assets` change (design.md §4.3).

---

## Phase 2: Foundational

**Purpose**: Register the new test modules so every story's tests are collected

- [X] T003 Add `from . import test_catalog_change_log` and `from . import test_catalog_documents_access` to `serichai-odoo/serichai_product_catalog/tests/__init__.py` (after the existing imports). Depends on T004 and T009 creating the files (do T003 together with the first of them).

**Checkpoint**: module version bumped, test modules registered.

---

## Phase 3: User Story 1 - View and download images and documents (Priority: P1) 🎯 MVP

**Goal**: Every internal user sees the product's product-level Documents in a Documents tab (images as a gallery first, other files as a list, each with a download link) and can download the original main photo.

**Independent Test**: As a plain internal user, open a product with two images and one PDF; check the gallery, the list, each download and the main-photo download (quickstart §2).

### Tests for User Story 1

- [X] T004 [P] [US1] (Outcome amended by CR-2/CR-5: 4 tests, no TC ids, see test-design.md §4.0) Create `serichai-odoo/serichai_product_catalog/tests/test_catalog_documents_access.py` with `TestCatalogDocumentsAccess(TransactionCase)` tagged `('post_install', '-at_install')`, users via `new_test_user` (manager: `base.group_user,product.group_product_manager`; plain: `base.group_user`), product fixture and `spec.pdf`/1x1 `photo.png` documents per test-design.md §6. Implement TC-010, TC-011, TC-012, TC-013, TC-014, TC-015, TC-016 exactly as in test-design.md §4.1.2 (methods `test_tc_0NN_<what>`; TC-011 reference in §5.2; follow `tests/test_catalog_access.py`). Covers US1 and US2 rights (FR-001, FR-002, FR-004, FR-006, NFR-002, SC-005, EC-4, contract errors `docs_write_refused`, `template_write_denied`). Verify: tests exist and fail before implementation. Note: these verify core ACL that no code of ours changes; TC-014's "0 entries" assertion only becomes meaningful after T010. If a TC already passes before implementation (pure core behaviour), record that in the task report rather than forcing a failure.

### Implementation for User Story 1

- [X] T005 [US1] Add the main-photo download node in `serichai-odoo/serichai_product_catalog/views/product_template_views.xml` (`product_catalog_view_form`): after the readonly `image_1024` node, `<field name="image_1920" widget="binary" readonly="1" filename="name" invisible="not image_1920" class="o_serichai_product_catalog_photo_download"/>` (design.md §4.1, FR-004, EC-3, contract catalog-product-page-ui §2). Depends on T004.
- [X] T006 [US1] (Outcome superseded by CR-1/CR-2: plain read-only `<list no_open="1">`, no kanban, no empty-state text, single node) Add `<page name="documents" string="Documents">` after the `purchase` page in `serichai-odoo/serichai_product_catalog/views/product_template_views.xml`, with the empty-state `<div class="text-muted" invisible="product_document_ids">No documents yet.</div>` and the READONLY `product_document_ids` node for `groups="!product.group_product_manager"`: inline `<kanban can_open="0">` with the card template from design.md §4.1 (thumbnail `<a href="/web/image/<att>" target="_blank">` + `<img src="/web/image/<att>/300x300">` for binary `image/*`; mimetype icon otherwise; name; external-link for `type == 'url'`; download `<a href="/web/content/<att>?download=true" download="">` otherwise; NO `type="delete"` link), classes `o_serichai_product_catalog_docs`, `o_serichai_product_catalog_doc_image`, `o_serichai_product_catalog_doc_file`. Product-level `product_document_ids` only (FR-001, FR-002, FR-003, FR-005, EC-1, EC-8). No chatter (FR-010). Depends on T005 (same file).
- [X] T007 [P] [US1] (Outcome amended by CR-1/CR-5: no Documents grid in SCSS; only the photo icon and <992 px rules remain) In `serichai-odoo/serichai_product_catalog/static/src/scss/catalog.scss`, inside a `.o_serichai_product_catalog_form` block: Documents grid (`.o_serichai_product_catalog_docs .o_kanban_renderer` as CSS grid `repeat(auto-fill, minmax(8rem, 1fr))`, gap `.5rem`; records containing `.o_serichai_product_catalog_doc_file` get `order: 1; grid-column: 1 / -1` via `:has()`), and the photo download icon style (`.o_serichai_product_catalog_photo_download a` font-size 0, `.fa` 1rem `color: var(--primary)`) per design.md §4.2 (FR-003, FR-004). Bootstrap CSS variables only. Frontend area; can run in parallel with T005/T006.

**Checkpoint**: US1 works for plain users; T004 TC-010, TC-015 pass.

---

## Phase 4: User Story 2 - Manage documents from the catalog (Priority: P2)

**Goal**: Product managers add and remove product-level documents from the catalog Documents tab; the same set shows in the standard Documents; others are refused by the core ACL.

**Independent Test**: As a manager add a file and remove another in the catalog tab, check the standard Documents; repeat as a plain user (quickstart §3).

### Tests for User Story 2

- Covered by T004 (`tests/test_catalog_documents_access.py`: TC-011, TC-012, TC-013, TC-016). One test task per test file; no extra test file for US2.

### Implementation for User Story 2

- [X] T008 [US2] (Outcome REMOVED by CR-2: no editable manager node; managers use the standard Documents) In the Documents page of `serichai-odoo/serichai_product_catalog/views/product_template_views.xml`, add the EDITABLE `product_document_ids` node for `groups="product.group_product_manager"` with `context="{'default_res_model': 'product.template'}"` and the same kanban card as T006 plus the `<a type="delete" class="fa fa-trash-o text-danger" aria-label="Remove" title="Remove"/>` link (design.md §4.1; FR-006, US2.AS1..AS3). The two nodes have exclusive `groups` (same pattern as `description`). The `product.document` ACL remains the real control; no Python. Depends on T006 (same file) and T004.

**Checkpoint**: T004 fully green (TC-010..TC-013, TC-015, TC-016; TC-014 needs T010).

---

## Phase 5: User Story 3 - Traceable changes to Internal Notes (Priority: P2)

**Goal**: A real change to Internal Notes (`description`), from any screen, adds one silent "Internal Notes updated" internal note (who, when, no old/new text) to the product's standard history. Document changes log nothing.

**Independent Test**: On a followed product, as a manager edit the notes from the catalog and from the standard form; check the standard form history and that nobody was notified (quickstart §4).

### Tests for User Story 3

- [X] T009 [P] [US3] Create `serichai-odoo/serichai_product_catalog/tests/test_catalog_change_log.py` with `TestCatalogChangeLog(TransactionCase)` tagged `('post_install', '-at_install')`, manager via `new_test_user`, product `Log P` with notes `<p>Old</p>`, helper `_catalog_entries(product)` (messages with `message_type == 'notification'`, diffed before/after). Implement TC-001, TC-002, TC-003, TC-004, TC-005, TC-006, TC-007, TC-008, TC-009 exactly as in test-design.md §4.1.1 (TC-001 reference in §5.1). Covers FR-008, FR-009, FR-010, FR-011, NFR-001, SC-001, SC-002, EC-2, EC-6, EC-7. Verify: tests exist and fail before implementation.

### Implementation for User Story 3

- [X] T010 [US3] (Outcome amended by CR-5: log inline in `write`, no `_notes_differ`/`_catalog_log`) In `serichai-odoo/serichai_product_catalog/models/product_template.py`: import `Markup` (markupsafe) and `is_html_empty` (`odoo.tools`); add module-level `_notes_differ(old, new)` (both empty per `is_html_empty` = unchanged, else `(old or '') != (new or '')`); override `ProductTemplate.write(vals)`: if `'description'` not in `vals` return `super().write(vals)`; otherwise capture `{tmpl.id: tmpl.description}` before, call `super()`, and for each template whose stored value differs call `tmpl._catalog_log(self.env._("Internal Notes updated"))`; return the result. Add `_catalog_log(self, text)` (`ensure_one`, `self._message_log(body=Markup('<p>%s</p>') % text)`). No create override (creation is not logged, TC-006). Existing fields/computes unchanged (design.md §4.1, contract product-change-log-api). Depends on T009.
- [X] T011 [US3] Run the test gate (see Constraints); all TCs in `tests/test_catalog_change_log.py` and `tests/test_catalog_documents_access.py` pass (TC-001..TC-016), and the existing catalog tests still pass. Depends on T010, T008.

**Checkpoint**: US3 complete; full backend suite green.

---

## Phase 6: User Story 4 - Read a product on a phone or tablet (Priority: P3)

**Goal**: Below 992 px the catalog product page stacks the photo and key information above the tabs with no sideways scrolling; desktop and every other screen unchanged.

**Independent Test**: Phone portrait (~375 px) and tablet; then check catalog cards, list and desktop product page for regressions (quickstart §5-7).

### Tests for User Story 4

- None in code (UI only, user decision; test-design.md §7). Verified by T014.

### Implementation for User Story 4

- [X] T012 [US4] In `serichai-odoo/serichai_product_catalog/static/src/scss/catalog.scss`, inside the `.o_serichai_product_catalog_form` block from T007, add `@media (max-width: 991.98px)`: `.o_serichai_product_catalog_layout { grid-template-columns: minmax(0, 1fr); }`, `.o_serichai_product_catalog_side { position: static; }`, `.o_serichai_product_catalog_hero_img { height: 220px; }`, `.o_notebook .nav { flex-wrap: wrap; }` (design.md §4.2; FR-012, FR-013). Keep the existing `@media (max-width: 575.98px)` block unchanged; no rule outside `.o_serichai_product_catalog_form`. Depends on T007 (same file).

**Checkpoint**: all stories implemented.

---

## Phase 7: Polish & Cross-Cutting Concerns

- [X] T013 (Labels amended by CR-1..CR-4: "No documents yet.", "Remove", "Open link" no longer used) Add Thai translations (and regenerate/append the `.pot` entries) for "Documents", "No documents yet.", "Download", "Remove", "Open link", "Internal Notes updated" in `serichai-odoo/serichai_product_catalog/i18n/th.po` and `serichai-odoo/serichai_product_catalog/i18n/serichai_product_catalog.pot` (NFR-003). Depends on T006, T008, T010.
- [ ] T014 Run the quickstart walkthrough `serichai-odoo/specs/020-catalog-comments-documents/quickstart.md` §1-7 (plain user, manager, change log, phone, tablet, no regression on cards/list/desktop/task Products tab) and record results in the feature report. Covers all UI items in test-design.md §7. Depends on T011, T012, T013.
- [ ] T015 [P] (team-lead / manual: outside area roots and outside the `serichai-odoo` git repo; not part of the feature commit) Update the `serichai_product_catalog` section of `/home/odoo/serichai-odoo/CLAUDE.md` (repo root) with the Documents tab (product-level, managers add/remove, no JS), main-photo download, the silent "Internal Notes updated" log in `product.template.write`, the <992 px product-page layout, the two new test files and spec `serichai-odoo/specs/020-catalog-comments-documents/`. Depends on T011.

---

## Phase 8: Post-review change requests (after Gate 3, 2026-12-17)

**Purpose**: Changes requested by the user after the approved build; see spec.md "Change Requests". Paths relative to `serichai-odoo/serichai_product_catalog/`.

- [X] T016 [US1] CR-1: Documents tab replaced by a read-only `<list no_open="1">` (File name, File Type, Updated, Download); removed the kanban cards, empty-state text, link icon and thumbnails in `views/product_template_views.xml`.
- [X] T017 [US2] CR-2: removed the editable manager node; one readonly `product_document_ids` node for all users. Managers add/remove in the standard Documents. `test_manager_adds_and_removes_documents` now asserts only the core manager right.
- [X] T018 [US1] CR-3: added computed non-stored `catalog_photo_filename` in `models/product_template.py` (`/` to `-`, extension sniffed from the bytes, default `png`, blank name `image`); photo download node uses `filename="catalog_photo_filename"`; test `test_photo_filename_keeps_extension`.
- [X] T019 CR-4: removed the Sales and Purchase tabs, the "Can be Purchased" filter, the Purchase badge, `purchase_ok` fields and `catalog_price_incl_tax`/`catalog_cost_incl_tax`/`catalog_margin`; `depends` is now `['product', 'project']` in `__manifest__.py`.
- [X] T020 CR-5: refactored tests to business logic only, no TC ids in names: `tests/test_catalog_change_log.py` (10), `tests/test_catalog_documents_access.py` (4); removed purchase-related tests from `test_product_catalog.py`, `test_catalog_access.py`, `test_catalog_new_product.py`, `test_product_line.py`.
- [X] T021 CR-5: Internal Notes log written inline in `product.template.write` (no helper methods); entry text "Internal Notes updated", silent.
- [X] T022 CR-5: review fixes: no link-scheme check (no links), removed ghost-card CSS and all Documents SCSS; `static/src/scss/catalog.scss` keeps the photo download icon rule and the <992 px rules only.
- [X] T023 Updated the spec folder to match the build: spec.md (Change Requests, superseded items), plan, research, data-model, design, contracts, test-design (TC to test mapping), quickstart, quality-report note.
- [X] T024 Gate: 48 tests, 0 failed with the test gate command (Constraints); also verified on a fresh DB without `purchase`.

**Open** (unchanged): T014 (walkthrough, updated quickstart) and T015 (root `CLAUDE.md` section: also mention the read-only Documents list, photo filename, removal of Sales/Purchase/cost/margin and `purchase` dependency).

---

## Dependencies & Execution Order

### Phase Dependencies

- Setup (T001-T002) → Foundational (T003, done together with T004/T009) → stories.
- US1 (T004-T007) → US2 (T008, same view file as T005/T006).
- US3 (T009-T011) is independent of US1/US2 code but T011 runs the whole suite, so it waits for T008.
- US4 (T012) depends only on T007 (same SCSS file).
- Polish (T013-T015) after all stories.

### Within Each User Story

- Test task first and failing (T004 before T005/T006/T008; T009 before T010).
- Same-file tasks are sequential: view file T005 → T006 → T008; SCSS T007 → T012; tests `__init__.py` T003.

### Parallel Opportunities

- T004 and T009 (two new test files) in parallel.
- T007 (frontend SCSS) in parallel with T005/T006 (backend view) and with T010 (model).
- T010 (model) in parallel with the view tasks T005/T006/T008.
- T015 in parallel with T013/T014.

---

## Parallel Example: after Setup

```bash
Task: "Create tests/test_catalog_documents_access.py (TC-010..TC-016)"      # T004
Task: "Create tests/test_catalog_change_log.py (TC-001..TC-009)"            # T009
Task: "Documents grid and photo icon SCSS in static/src/scss/catalog.scss"  # T007
```

---

## Implementation Strategy

### MVP First (User Story 1)

1. T001-T003 → T004 → T005-T007.
2. Validate quickstart §2 as a plain user.

### Incremental Delivery

1. US1 (view + download) → US2 (manager add/remove) → US3 (silent notes log) → US4 (mobile).
2. Each story is checked with its quickstart section; backend gate after US3.

---

## Phase 8b: Close

- [X] T025 CR-6: merged the test files by model into `tests/test_product_template.py` and `tests/test_product_document.py`; `tests/__init__.py` updated; gate 48 tests, 0 failed. Spec, plan, design and test-design updated and the spec set to Closed.

---

## Notes

- 25 tasks: Setup 2, Foundational 1, US1 4, US2 1, US3 3, US4 1, Polish 3, Post-review change requests 10 (T016-T025).
- Status: closed. Test files merged by model in T025 (`test_product_template.py`, `test_product_document.py`); earlier task text keeps the original file names as history.
- Each TC in test-design.md §4 maps to T004 (TC-010..TC-016) or T009 (TC-001..TC-009); current test method names in test-design.md §4.0.
- Commit tags per `.sdd.config.json` (e.g. `[IMP]`, `[I18N]`, `[DOCS]`); no Claude attribution lines (CLAUDE.md).
