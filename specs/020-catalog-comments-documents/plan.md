# Implementation Plan: Catalog Documents, Change Log and Mobile Product Page

**Branch**: `020-catalog-comments-documents` | **Date**: 2026-12-17 | **Spec**: [spec.md](./spec.md)

**Input**: `specs/020-catalog-comments-documents/spec.md` (Gate 1: comments removed; Gate 2: document logging removed, product-level documents only). Findings in
[research.md](./research.md); review aid in [design.md](./design.md).

> **Amended after Gate 3 by change requests CR-1..CR-5 (spec.md, end).** Items 1-2 below describe the first build; the current state is: read-only `<list no_open="1">` Documents tab (no kanban, no manager node, no Documents SCSS), photo download named by computed `catalog_photo_filename`, Sales/Purchase tabs and purchase/cost/margin removed, `depends = ['product', 'project']`, log written inline in `write` (no `_catalog_log`).

## Summary

Extend `serichai_product_catalog` (19.0.1.3.0 → 19.0.1.4.0), native views + SCSS only, no JavaScript:

1. **Documents tab** (first build; superseded by CR-1/CR-2) on `product_catalog_view_form`: the standard `product.template.product_document_ids`
   One2many rendered as an inline kanban. Images and other files come from the same record set; SCSS
   (`order` + full-width rows via `:has()`) puts the image tiles first as a gallery and the other files
   below as a list. Plain `<a>` links serve thumbnails (`/web/image/<attachment>`), the larger view
   (`/web/image/<attachment>` in a new tab) and downloads (`/web/content/<attachment>?download=true`).
   Two field nodes with exclusive `groups` (as for `description` in 012): editable for product
   managers (Add / delete), readonly for others. The `product.document` ACL stays the real control.
2. **Main-photo download**: a readonly `binary` widget node on `image_1920` (`filename="name"`), shown
   only when a photo exists, overlaid as an icon on the hero image.
3. **Silent change log** (server, so every screen is covered): `product.template.write` logs
   "Internal Notes updated" when `description` really changes, through `mail.thread._message_log`
   (internal note, `mt_note`, no notification). Document add/remove is **not** logged (Gate 2), and no
   code touches `product.document` or `ir.attachment`: document rights and the standard creation of
   documents from history attachments stay exactly as in core.
4. **Phone/tablet layout**: one `@media (max-width: 991.98px)` block scoped to
   `.o_serichai_product_catalog_form` stacks the side column above the tabs. Desktop rules and every
   other view untouched.

No new model, stored field, group, ACL, record rule, controller or migration.

## Technical Context

**Language/Version**: Odoo 19.0, Python 3.12, XML views, SCSS.

**Primary Dependencies**: `product` (brings `mail`, `product.document`) and `project`. `purchase` dropped by CR-4.

**Storage**: N/A (no schema change). Log entries are standard `mail.message` rows. See
[data-model.md](./data-model.md).

**Testing**: Odoo `TransactionCase`, `@tagged('post_install', '-at_install')`, backend business logic only
(user decision): the Internal Notes log, its silence, and the core document rights the tab relies on. UI is checked by the quickstart
walkthrough. TCs in [test-design.md](./test-design.md).

**Target Platform**: Odoo web client (desktop, phone portrait ~375 px, tablet) on the existing Linux deployment.

**Project Type**: Odoo addon in `serichai-odoo/`. Areas `backend` (Python/XML) and `frontend`
(`static/src/scss/catalog.scss` only).

**Performance Goals**: no extra query per catalog card/list row (the Documents field is only on the
form). Logging adds one `mail.message` insert per product whose notes changed.

**Constraints**: never edit `odoo/`; no override of `product.document` / `ir.attachment` (Gate 2); no
chatter on the catalog form (FR-010); SCSS only Bootstrap CSS variables, `o_serichai_product_catalog`
prefix, mobile rules scoped to the catalog form (FR-013).

**Scale/Scope**: 1 modified model file (`product_template.py`), 1 view file, 1 SCSS file, manifest,
`th.po`/`.pot`, 2 new test files (14 tests) and purchase-related tests removed from 4 existing test files (CR-5).

## Constitution Check

*Before Phase 0 and re-checked after Phase 1 (no change).*

| Principle / standard | Result | Note |
|----------------------|--------|------|
| I Extend, never fork | Pass | `_inherit` on `product.template` only; view edits inside our own view; core `product.document` model, ACL and download routes reused unchanged |
| II Odoo conventions | Pass | `@api.model_create_multi`, `super()` everywhere, `self.env._()` with named placeholders, `<list>`/`invisible=` syntax, one file per inherited model |
| III Security by default | Pass | No new model or right. Add/remove is enforced by the existing `product.document` ACL (managers only) and `product.template` write ACL; the hidden controls are UX only. `_message_log` runs as sudo by core design; it is called only after `super().write()` passed the ACL (research R4) |
| IV Test what you change | Deviation (justified) | Every log rule tested, positive and negative; document rights the tab relies on checked per role ([test-design.md](./test-design.md)). New view/SCSS behaviour has no code test by user decision; see Complexity Tracking |
| V Spec first | Pass | Every FR traced in design.md section 4 |
| Backend standards | Pass | One override in the existing `models/product_template.py`; manifest version bump; Thai in `i18n/th.po` |
| Frontend standards | Pass | No JavaScript (research R1); SCSS 4-space, ≤ 80 chars, `o_serichai_product_catalog_*` classes, Bootstrap CSS variables only |

Complexity Tracking: one justified deviation (Principle IV, UI behaviour not covered by code tests).

## Project Structure

### Documentation (this feature)

```text
specs/020-catalog-comments-documents/
├── intent.md
├── spec.md
├── plan.md              # this file
├── research.md
├── data-model.md
├── quickstart.md
├── design.md
├── test-design.md
├── contracts/
│   ├── catalog-product-page-ui.md
│   └── product-change-log-api.md
└── tasks.md             # /speckit-tasks
```

### Source Code

```text
serichai-odoo/serichai_product_catalog/
├── __manifest__.py                     # version 19.0.1.4.0
├── models/product_template.py          # write(): Internal Notes log (inline); catalog_photo_filename
├── views/product_template_views.xml    # Documents list page, photo download node; no Sales/Purchase
├── static/src/scss/catalog.scss        # photo download icon, <992px stacking (no Documents rules)
├── i18n/{th.po,serichai_product_catalog.pot}
└── tests/
    ├── __init__.py
    ├── test_product_template.py      # new (catalog views, access, create, change log)
    └── test_product_document.py   # new (document rights)
```

**Structure Decision**: extend the existing addon; all catalog views stay in one view file (as 012/018).
No new model file: the only override is on `product.template`, already in `models/product_template.py`.

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
|-----------|------------|--------------------------------------|
| Principle IV: new view behaviour (Documents tab and its per-role readonly/editable copy, no history area on the catalog form, main-photo download node) and the <992 px SCSS layout have no Odoo test | User decision (2026-12-17, test design): tests cover business logic only, not UI checking. Replacement check: quickstart walkthrough (tasks.md T014), covering every item in test-design.md §7. Server-side rights the tab relies on are still tested (TC-010..TC-016) and the view arch is validated on module update by the test gate | A view-structure `TransactionCase` (arch contains the Documents page, no chatter, editable node only for managers) was offered at analyze; the user chose to record this deviation instead (2026-12-17) |

## API Contracts

- [contracts/catalog-product-page-ui.md](./contracts/catalog-product-page-ui.md): delta on the catalog form
  (spec 012): read-only Documents list, photo download node and filename, CSS class hooks.
  Provider `backend` (view XML); consumers Odoo web client and `frontend` (`catalog.scss`).
- [contracts/product-change-log-api.md](./contracts/product-change-log-api.md): which `product.template` writes
  produce the silent "Internal Notes updated" `mail.message`, its shape, access errors. Provider `backend`; consumers the
  standard product form chatter (no code of ours) and any RPC/web client writer.

## Design Sketches

Key implementation snippets for review live in [design.md](./design.md).

## Test Design

Test cases, fixtures and coverage mapped to acceptance criteria live in [test-design.md](./test-design.md).
