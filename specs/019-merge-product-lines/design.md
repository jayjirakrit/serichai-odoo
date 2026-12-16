# Design: Merge Task Product Lines into the Product Catalog

Spec: `spec.md` · Plan: `plan.md` · Contracts: `contracts/no-contract-changes.md` · Tests: `test-design.md` · Research: `research.md`

## 1. Approach

Move 5 files of `serichai_project_product` into `serichai_product_catalog` with their content unchanged, add `project` to the Catalog
dependencies and delete the old addon directory. i18n entries are merged and one test file moves. No migration: the old addon was never
installed in production (research R1, R2). Area `frontend` and every other addon are untouched.

## 2. Key decisions

| Decision | Choice | Why / trade-off |
|---|---|---|
| Migration | None | Nothing to carry over in production; dev DBs uninstall the old addon first (research R2) |
| Xml id names | Unchanged | No rename, lookups and translations keep working |
| Dependency | add `project` (no `mrp`); drop redundant `account` | FR-002; Accounting still installed via `purchase` |
| Version | Left at `19.0.1.3.0` | No reason to bump |
| Tests | Moved unchanged, none added | User decision, SC-004 |

## 3. Flow

```text
fresh -i serichai_product_catalog: project installed as dependency -> model/table, ACL, task view and th.po created under the Catalog
-u on a DB that never had the old addon: same objects created on update
```

## 4. Key files

| Requirements | Key files |
|---|---|
| FR-002, FR-004 | `__manifest__.py` (Modified) |
| FR-001, FR-005, SC-001 | `models/project_task_product_line.py`, `models/project_task.py`, `views/project_task_views.xml`, `security/ir.model.access.csv` (Moved) |
| FR-001 (labels) | `i18n/th.po`, `i18n/serichai_product_catalog.pot` (Modified) |
| SC-004, NFR-001 | `tests/test_product_line.py` (Moved), `tests/__init__.py` (Modified) |
| FR-003, FR-006, FR-007, SC-002, SC-003 | delete `serichai_project_product/`; `CLAUDE.md` (Modified, task; spec 017 left untouched) |

### 4.1 backend

#### serichai_product_catalog/__manifest__.py — Modified — FR-002, FR-004
**Before** (`__manifest__.py:9-13`)
```python
    'depends': ['product', 'account', 'purchase'],
    'data': [
        'views/product_template_views.xml',
    ],
```
**After**
```python
    'depends': ['product', 'purchase', 'project'],
    'data': [
        'security/ir.model.access.csv',
        'views/product_template_views.xml',
        'views/project_task_views.xml',
    ],
```
**Change**: add `project`, drop redundant `account` (`purchase` depends on it, so no behavior change), data order (ACL first).
**Tests**: TC-020, TC-021 (ACL loaded), TC-040 (view loaded).

#### serichai_product_catalog/models/project_task_product_line.py — Moved — FR-001
Content identical to `serichai_project_product/models/project_task_product_line.py` (model, constraint `_quantity_non_negative`, `_check_product_is_active_goods`, `action_open_catalog`).
Only the location changes; the reference below stays valid because the view now lives in the same module.
```python
'views': [(self.env.ref('serichai_product_catalog.product_catalog_view_form').id, 'form')],
```
`models/project_task.py` (moved, identical): `product_line_ids = fields.One2many('project.task.product.line', 'task_id', string="Products")`.
`models/__init__.py`: add `from . import project_task_product_line` then `from . import project_task` (same order as before: the line model first).
**Tests**: TC-001..TC-017, TC-030..TC-035.

#### serichai_product_catalog/views/project_task_views.xml — Moved — FR-001
Identical to the old file; the xpath stays `//page[@name='description_page']` `position="after"` on `project.view_task_form2`; page `name="product_line_page"`, xml id `project_task_view_form`.
```xml
<xpath expr="//page[@name='description_page']" position="after">
    <page string="Products" name="product_line_page">
        <field name="product_line_ids" nolabel="1"> <list editable="bottom">
            product_id / quantity / product_uom_id / button action_open_catalog
```
`security/ir.model.access.csv` (moved, identical): `access_project_task_product_line_user,...,model_project_task_product_line,base.group_user,1,1,1,1`.
**Tests**: TC-040, TC-041, TC-042, TC-043, TC-020, TC-021.

#### serichai_product_catalog/i18n/th.po (and .pot) — Modified — FR-001
Add the 9 entries of the old file that are new, prefix `serichai_project_product` becomes `serichai_product_catalog` (including `code:addons/...` paths).
For the already present `Product` and `Products`, add location lines to the existing entry:
```po
#: model:ir.model.fields,field_description:serichai_product_catalog.field_project_task__product_line_ids
#: model_terms:ir.ui.view,arch_db:serichai_product_catalog.project_task_view_form
msgid "Products"
msgstr "สินค้า"
```
`Product` gets `...field_project_task_product_line__product_id`. Strings and Thai text unchanged.
**Tests**: none (translation load is visible in quickstart C).

#### serichai_product_catalog/tests/__init__.py — Modified; tests/test_product_line.py — Moved — SC-004
`test_product_line.py` moves byte for byte (4 classes, tags `post_install, -at_install`, constant `CATALOG_VIEW` stays valid). Add `from . import test_product_line`.
**Tests**: all of test_product_line.py.

### 4.2 frontend
Not applicable: no `static/` change.

## 5. Data & contracts touched

Module ownership only, see `data-model.md`. No contract (`contracts/no-contract-changes.md`).

## 6. Risks, gaps & mismatches

- A dev DB that still has the old addon installed must uninstall it before its directory is deleted (research R2); no code handles it.
- CLAUDE.md mismatches to fix in the doc task (also: the Catalog line "Depends on `product`, `account` and `purchase`" becomes "`product`, `purchase` and `project`"): "No new model, field, group or ACL" (Catalog), stale `test_product_line_{model,...}` test names, the old section and its gate.
- Catalog now requires `project`: installing it on a DB without Project pulls Project in (accepted in the spec).

## 7. Open questions

None.
