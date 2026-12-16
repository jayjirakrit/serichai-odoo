# Implementation Plan: Merge Task Product Lines into the Product Catalog

**Branch**: `019-merge-product-lines` | **Date**: 2026-12-16 | **Spec**: [spec.md](spec.md)

**Input**: `spec.md`, `intent.md`. Reference behavior: `specs/017-task-product-lines/` (kept untouched as history).

## Summary

Move `project.task.product.line`, its `project.task` O2M field, the task-form **Products** tab, the model ACL, the Thai translations and the
test file from `serichai_project_product` into `serichai_product_catalog` without changing any behavior, label or permission. The Catalog gains
`project` in `depends` (not `mrp`) and drops the redundant `account` (still installed through `purchase`). The old addon directory is deleted. The old addon was never installed in production, so no data
migration exists: installs are a fresh `-i` of the Catalog or a `-u` on a DB that never had the old addon (see [research.md](research.md)).

## Technical Context

**Language/Version**: Python 3.12, Odoo 19.0 (XML views, CSV ACL, `.po`)

**Primary Dependencies**: `product`, `purchase` (brings `account`), new `project` (all core); redundant `account` entry dropped

**Storage**: PostgreSQL; table `project_task_product_line` unchanged, now created by the Catalog ([data-model.md](data-model.md))

**Testing**: Odoo `TransactionCase`; 1 moved file, no new tests ([test-design.md](test-design.md))

**Target Platform**: production (Catalog only), fresh DBs; dev DBs `serichai-db` and `serichai-test-012` need a prior uninstall of the old addon (research R2)

**Project Type**: Odoo addon consolidation (area `backend`; `frontend` untouched, no `static/` change)

**Performance Goals**: N/A

**Constraints**: no behavior/label/permission change; no stub of the old addon; no `serichai_project_mo` change

**Scale/Scope**: 4 source files + 1 ACL csv + 1 view file + 1 test file moved; manifest, `models/__init__.py`, `tests/__init__.py`, `th.po`/`.pot`, CLAUDE.md edited

## Constitution Check

| Principle / standard | Status |
|---|---|
| I Extend, never fork | Pass: `_inherit` + view inheritance only; no `odoo/` or `muk_web_theme/` change |
| II Odoo conventions | Pass: file and xml-id names kept; `security/ir.model.access.csv` first in `data`, views after |
| III Security by default | Pass: ACL moves unchanged (`base.group_user` CRUD, portal none; ACL-only is the 017 decision) |
| IV Test what you change | Pass by user decision: the 017 tests move unchanged, none added (SC-004) |
| V Spec first | Pass: spec 019 |
| Commit tags | `[MOV]`/`[REM]`/`[IMP]` per Odoo guidelines, module names in headers |

No violation, Complexity Tracking empty. Re-checked after Phase 1: unchanged.

## Project Structure

### Documentation (this feature)

```text
specs/019-merge-product-lines/
├── spec.md  intent.md  plan.md  research.md  data-model.md  quickstart.md
├── design.md  test-design.md
├── contracts/no-contract-changes.md
└── tasks.md             # /speckit-tasks
```

### Source Code (after the change)

```text
serichai-odoo/serichai_product_catalog/
├── __manifest__.py                     # M: depends -account +project, data +2 files
├── models/__init__.py                  # M: +2 imports
├── models/project_task_product_line.py # moved, content unchanged
├── models/project_task.py              # moved, content unchanged
├── security/ir.model.access.csv        # moved, content unchanged
├── views/project_task_views.xml        # moved, content unchanged
├── i18n/th.po, i18n/serichai_product_catalog.pot  # M: entries merged, module name changed
└── tests/test_product_line.py, tests/__init__.py  # moved / M: +1 import
serichai-odoo/serichai_project_product/ # DELETED entirely (incl. __pycache__)
CLAUDE.md                               # M: documentation task
```

**Structure Decision**: single backend area, one addon absorbs the other; no new directory except `security/`.

## API Contracts

None: see `contracts/no-contract-changes.md`.

## Design Sketches

[design.md](design.md). Test mapping: [test-design.md](test-design.md).
