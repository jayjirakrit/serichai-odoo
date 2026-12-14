# Quickstart: Task Product Lines

## Install and test

```bash
cd odoo
../.venv/bin/python3 odoo-bin --addons-path=addons,../muk_web_theme,../serichai-odoo \
  -d serichai-test-012 -i serichai_project_product --test-enable --stop-after-init \
  --test-tags /serichai_project_product      # first run; later use -u
```

Dev DB: `-d serichai-db -i serichai_project_product` (needs `serichai_product_catalog` installed first).

## Browser walkthrough (debug mode, no JavaScript to build)

1. As a Project User, open a task: the **Product** tab shows an empty list (US1.AS1).
2. Add a line: pick a product (services and archived products are not offered); quantity starts at 1 and the unit
   is the product's unit (US1.AS2). Save, reload: the line is still there (SC-004).
3. Enter -1 as quantity: refused on save (US1.AS4). Enter 0 and 2.5: accepted. Add the same product twice (US1.AS5).
4. Click the external-link button on a row: the product's Catalog page opens; browser Back returns to the task
   (US2.AS1, AS2, SC-002).
5. Archive that product, reopen the task: the line is still listed (EC-1).
6. Sign in as any internal user: lines can be added, edited and removed, and the button opens the Catalog page (US3).
   A portal user has no access to lines (FR-006). Cost/supplier data is absent for users without the Purchase group (NFR-001).
7. Block Catalog read for a test user (record rule on `product.template`): clicking shows the message, not a
   blank page (EC-2, FR-012).
