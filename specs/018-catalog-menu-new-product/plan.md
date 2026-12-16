# Implementation Plan: Catalog Menu, New Product Button and Zero-Price Hiding

**Branch**: `018-catalog-menu-new-product` | **Date**: 2026-12-14 | **Spec**: [spec.md](./spec.md)

**Input**: `specs/018-catalog-menu-new-product/spec.md`. Findings in [research.md](./research.md); review aid in [design.md](./design.md).

## Summary

Extend the existing addon `serichai_product_catalog` (XML views only, no new dependency):

1. The top-level **Catalog** menu loses its own action and becomes a parent with two children: **Catalog**
   (existing action) and **Products** (the `product` module's own `product.product_template_action`), shown to every
   internal user (`base.group_user`); the standard ACL decides what they can do inside it.
2. **New**: a native header button (`<header><button type="action" display="always" groups="product.group_product_manager">`)
   in both kanban and list, opening a small act_window on `product.template` (standard form, `target=current`, so the
   user stays in the form after saving). Roots keep `create="0"`. Only product managers see the button (group strip
   by the server) and only they hold the `create` ACL (the real control).
3. Zero price: `list_price` is hidden when 0 on the kanban card (`t-if`), the list cell and the form header
   (`invisible="not list_price"`). The Sales tab tile is untouched.

No new model, field, group, ACL, record rule, JavaScript or SCSS.

## Technical Context

**Language/Version**: Odoo 19.0, XML views, Python 3.12 (tests only). No production Python.

**Primary Dependencies**: `product`, `account`, `purchase` (existing). No new dependency.

**Storage**: N/A (no schema change). See [data-model.md](./data-model.md).

**Testing**: Odoo `TransactionCase`, `@tagged('post_install', '-at_install')`, arch inspection through
real access checks per user and data reads, `--test-tags /serichai_product_catalog`. Business logic only; view wiring and rendering are checked in the quickstart walkthrough. TCs in [test-design.md](./test-design.md).

**Target Platform**: Odoo web client on the existing Linux deployment.

**Project Type**: Odoo addon inside `serichai-odoo/`. Area `backend` only; area `frontend` untouched (no `static/`
change, no JavaScript, no SCSS).

**Performance Goals**: None; no query added (existing 5000-product test stays valid).

**Constraints**: Visibility follows existing permissions only (FR-003, FR-010); never edit `odoo/` core; Odoo 19 syntax
(`<list>`, `invisible=` expressions, no `attrs`).

**Scale/Scope**: 1 view file, 1 manifest, `th.po`/`.pot`, 2 new test files + 1 edited test.

## Constitution Check

| Principle / standard | Result | Note |
|----------------------|--------|------|
| I Extend, never fork | Pass | Reuses `product.product_template_action` by reference; no core/MuK edit, no copy of the standard action |
| II Odoo conventions | Pass | Menu ids `<model>_menu...`, action id `..._action_<detail>`, `<list>`, `invisible=` expressions, `<menuitem>` shortcut |
| III Security by default | Pass | No model, ACL or rule added. Menu/button groups are existing groups; creation is enforced by the existing ACL (button hiding is not the control). Standard Products list shows Cost to internal users: research R8 |
| IV Test what you change | Pass | Positive and negative per role (real access checks) in [test-design.md](./test-design.md); existing tests asserting the old menu action are updated |
| V Spec first | Pass | Every FR traced in design.md section 4 |
| Backend standards | Pass | XML only; `th.po` updated; manifest `data` list unchanged (same file), version bump only |
| Frontend standards | N/A | Native views, no `static/` change |

Re-check after Phase 1: no change. Complexity Tracking: no violation.

## Project Structure

### Documentation (this feature)

```text
specs/018-catalog-menu-new-product/
├── spec.md
├── plan.md              # this file
├── research.md
├── data-model.md
├── quickstart.md
├── design.md
├── test-design.md
├── contracts/
│   └── catalog-menu-ui.md
└── tasks.md             # /speckit-tasks
```

### Source Code

```text
serichai-odoo/serichai_product_catalog/
├── __manifest__.py                    # version bump
├── views/product_template_views.xml   # menus, header New button, price edits, new-product action
├── i18n/{th.po,serichai_product_catalog.pot}   # "Products" menu, action name
└── tests/
    ├── test_product_catalog.py        # edit: menu assertions of feature 012
    ├── test_catalog_access.py         # new: who sees Products, who can create, no new permission
    └── test_catalog_new_product.py    # new: New path creates a standard product; price data unchanged
```

**Structure Decision**: extend the existing addon; one view file keeps all catalog views/menus together (as in 012).
Tests added as two files by concern (the 012 file is already 360 lines) and registered in `tests/__init__.py`.

## Complexity Tracking

None.

## API Contracts

- [contracts/catalog-menu-ui.md](./contracts/catalog-menu-ui.md): UI contract of the Catalog menu tree, the
  **New** header button (kanban and list) and the zero-price display. Provider: `serichai_product_catalog`
  (backend); consumer: Odoo web client (no code of ours). No cross-area API.

## Design Sketches

Key implementation snippets for review live in [design.md](./design.md).

## Test Design

Test cases, fixtures and coverage mapped to acceptance criteria live in [test-design.md](./test-design.md).
