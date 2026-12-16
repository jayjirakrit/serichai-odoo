# Quickstart: Merge Product Lines into the Catalog

## Dev DBs that have the old addon installed (not production)

`serichai-db` and `serichai-test-012` show `serichai_project_product` installed. Before deleting its directory, uninstall it normally in Apps (this drops its table; the 2 dev lines in `serichai-db` are accepted as lost), or recreate the DB. No code handles this.

## Install / upgrade

- Fresh DB: `cd odoo && ../.venv/bin/python3 odoo-bin --addons-path=addons,../muk_web_theme,../serichai-odoo -d <db> -i serichai_product_catalog --stop-after-init`. `project` is installed with it; `mrp` is not. Manifest `depends` is `['product', 'purchase', 'project']`; Accounting stays installed through Purchase.
- Existing DB that never had the old addon: same with `-u serichai_product_catalog`.

## Verify

Open a task in debug mode as an internal user: tab **Products** right after Description, add a line (quantity defaults to 1, unit shown), the arrow button opens the Catalog product page, Thai labels (`สินค้า`, `จำนวน`, `หน่วย`, `เปิดหน้าสินค้า`) show. Apps list: no "Serichai Project Products", and Accounting is still installed (via Purchase). Portal user has no access.

## Gate (backend)

```bash
cd odoo && ../.venv/bin/python3 odoo-bin --addons-path=addons,../muk_web_theme,../serichai-odoo \
  -d serichai-test-012 -u serichai_product_catalog --test-enable --test-tags /serichai_product_catalog --stop-after-init
```
Use `-i` instead of `-u` for a fresh DB. The 3 existing Catalog test classes plus the 4 moved Products-tab classes must pass, with no module warning.
