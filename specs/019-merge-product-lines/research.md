# Research: Merge Product Lines into the Catalog

No NEEDS CLARIFICATION remain.

## Facts

- `serichai_project_product` was never installed in production. The only installs are a fresh `-i serichai_product_catalog` or a `-u` of the Catalog on a DB that never had the old addon.
- Catalog has no `security/` dir, one model file, 3 test classes with no name clash; "Product" and "Products" already exist in its `th.po`/`.pot` with the same Thai text.
- `serichai-db` and `serichai-test-012` currently show the old addon installed (dev data only; `serichai-db` has 2 lines).

## R1 No migration

Because no production data exists, no migration, data handover or version bump is planned. The Catalog simply defines the model, ACL and view under its own module name. Version stays `19.0.1.3.0`.

## R2 Development databases (not production)

On a dev DB where the old addon happens to be installed (`serichai-db`, `serichai-test-012`), uninstall it normally from Apps (or `-u base`-style button uninstall) **before** its directory is deleted, or recreate the DB. Uninstall drops its table; the 2 lines in `serichai-db` are dev data and are accepted as lost. No code handles this. If the directory is deleted first, Odoo only warns that the installed module is missing, but its leftover records conflict with the Catalog's new ones; do the uninstall first.

## R3 Manifest and data order

`depends`: `['product', 'purchase', 'project']` (FR-002, no `mrp`). The redundant `account` is dropped (user decision): `purchase` already depends on `account`, so Accounting stays installed through Purchase, `taxes_id`/`supplier_taxes_id` and `compute_all` stay available, installs and existing DBs are unaffected and no behavior changes. `data`: `security/ir.model.access.csv` first (its `model_id:id` `model_project_task_product_line` resolves in the Catalog namespace), then `views/product_template_views.xml`, then `views/project_task_views.xml`. `action_open_catalog` keeps `serichai_product_catalog.product_catalog_view_form` (now the same module). The xpath `//page[@name='description_page']` position `after` on `project.view_task_form2` is kept byte-identical. Xml id names are kept.

## R4 Tests

No test is written. `tests/test_product_line.py` moves unchanged (full xml ids, `post_install, -at_install` tags: no import change); `tests/__init__.py` gets one import. Tag `/serichai_product_catalog` then selects the 3 existing classes plus the 4 moved ones. CLAUDE.md's `test_product_line_{model,security,open,view}.py` is stale: the real file is the single `test_product_line.py`.

## R5 i18n

Move the old `th.po` entries into the Catalog `th.po` and `.pot`: change the module prefix; for `Products` and `Product` (already present, same Thai) append the new `#:` location lines to the existing entry (duplicate `msgid` is invalid). Code locations point to `addons/serichai_product_catalog/models/project_task_product_line.py`.

## R6 Conflicts with Catalog statements

- "No new model, field, group or ACL" (CLAUDE.md, Catalog) becomes untrue: reworded in the documentation task.
- "No JavaScript" and "never put cost in kanban/list" stay true (TC-033/035 guard cost).
- Addons-path and `tools/run/run_odoo.sh` already include `serichai-odoo/`: no change. Constitution Technology Standards do not name the old addon: no amendment.
- Spec 017 stays as history; the CLAUDE.md pointer to it moves into the Catalog section.
