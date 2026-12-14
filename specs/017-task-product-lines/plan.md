# Implementation Plan: Task Product Lines

**Branch**: `017-task-product-lines` | **Date**: 2026-12-13 | **Spec**: [spec.md](./spec.md)

**Input**: `specs/017-task-product-lines/spec.md`. Findings in [research.md](./research.md); code review aid in [design.md](./design.md).

## Summary

New addon `serichai_project_product`: a one-to-many model `project.task.product.line` (product, quantity, unit
related to the product) and a **Product** tab on the task form with an editable list. A row button opens the
product's Catalog page (feature 012 form view) through an object method returning an act_window; native views only,
no JavaScript. Security is the plain model ACL only (`base.group_user` full CRUD, portal none): lines are NOT tied to the task's permissions (explicitly out of scope, user decision).

## Technical Context

**Language/Version**: Python 3.12, Odoo 19.0 (XML views). No JavaScript.

**Primary Dependencies**: `project`, `product`, `serichai_product_catalog` (target form view). No dependency on
`serichai_project_mo`, `serichai_project_access` or `serichai_project_security`.

**Storage**: PostgreSQL. New table `project_task_product_line`; no change to existing tables. See [data-model.md](./data-model.md).

**Testing**: Odoo `TransactionCase`, `@tagged('post_install', '-at_install')`, `--test-tags /serichai_project_product`.

**Target Platform**: Odoo web client, Linux server (existing deployment).

**Project Type**: Odoo addon inside `serichai-odoo/` (area `backend`; area `frontend` untouched).

**Performance Goals**: Task form loads one extra One2many; typically under 20 lines.

**Constraints**: Model ACL (constitution III); no `sudo()`; no cost/supplier field (NFR-001).

**Scale/Scope**: One model, one task view inheritance, 1 ACL line, `th.po`.

## Constitution Check

| Principle / standard | Result | Note |
|----------------------|--------|------|
| I Extend, never fork | Pass | `_inherit` of `project.task`, view inheritance; no core or MuK edit |
| II Odoo conventions | Pass | file/XML id naming, `models.Constraint`, `self.env._()`, `<list>`, `invisible=`/`readonly=` expressions |
| III Security by default | Pass | Model ACL only (`base.group_user` CRUD, portal none), no `sudo()`; task-tied access is out of scope |
| IV Test what you change | Pass | positive and negative access tests; see test-design.md |
| V Spec first | Pass | every FR/NFR traced in test-design coverage matrix |
| Frontend: prefer native views | Pass | zero JavaScript; frontend area has no tasks |
| Reference code | Pass | `serichai_project_mo` (task inherit, tests), `serichai_product_catalog` (target view) |
| Many2many same-table rule | N/A | no many2many added |

Re-evaluated after design: no violation.

## Project Structure

### Documentation (this feature)

```text
specs/017-task-product-lines/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── design.md
├── test-design.md
├── contracts/
│   ├── task-product-line-api.md
│   ├── task-product-tab-api.md
│   └── catalog-open-action-api.md
└── tasks.md             # /speckit-tasks, not created here
```

### Source Code (repository root `serichai-odoo/`)

```text
serichai_project_product/
├── __init__.py
├── __manifest__.py
├── models/
│   ├── __init__.py
│   ├── project_task.py                  # product_line_ids
│   └── project_task_product_line.py     # model, constraints, action_open_catalog
├── security/
│   └── ir.model.access.csv
├── views/project_task_views.xml         # Product tab
├── i18n/th.po
└── tests/
    ├── __init__.py
    ├── common.py
    └── test_product_line.py
```

**Structure Decision**: a new small addon (research R1); chain `serichai_project_product` -> `serichai_product_catalog`
and -> `project`. `CLAUDE.md` gets an addon paragraph at implement time.

## Complexity Tracking

No violations; no exceptions to justify.

## API Contracts

| Contract | Producer -> consumer |
|----------|----------------------|
| `contracts/task-product-line-api.md` | backend model (ORM/RPC) -> task form, RPC clients |
| `contracts/task-product-tab-api.md` | backend view inheritance of `project.view_task_form2` -> task form users (delta) |
| `contracts/catalog-open-action-api.md` | backend `action_open_catalog` -> web client action service; consumes 012 form view (delta) |

Frontend area: no contract, no tasks.

## Design Sketches

Key implementation snippets for review live in `design.md`.

## Test Design

Test cases, fixtures and coverage mapped to acceptance criteria live in `test-design.md`.

## Gates (from `.sdd.config.json`)

- backend: `cd odoo && ../.venv/bin/python3 odoo-bin --addons-path=addons,../muk_web_theme,../serichai-odoo -d serichai-test-012 -u serichai_project_product --test-enable --test-tags /serichai_project_product --stop-after-init` (use `-i` on the first run).
- frontend: eslint / browser walkthrough not applicable beyond `quickstart.md` step 4 (no `static/` files).
