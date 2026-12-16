# Quickstart: verify feature 018

Prereq: test DB `serichai-test-012`. Users: A = internal only; C = Product manager (`product.group_product_manager`).
This walkthrough also covers every spec item that is not an automated test (see test-design.md section 7).

1. Update and run tests (gate):
   `cd odoo && ../.venv/bin/python3 odoo-bin --addons-path=addons,../muk_web_theme,../serichai-odoo -d serichai-test-012 -u serichai_product_catalog --test-enable --test-tags /serichai_product_catalog --stop-after-init`
   Expect: update without warnings (no new dependency), all tests green.
2. Upgrade check (DB that had 012): after `-u`, debug mode > Settings > Technical > Menu Items > Catalog: **Action is
   empty**, two children exist (FR-001).
3. As A: Catalog app offers **Catalog** and **Products**. **Products** opens the standard list/cards, identical to the
   standard screen (US1.AS1-2, SC-004). Note the Cost column and cost on the form are visible to A (research R8,
   accepted). Saving a change is refused (US1.AS3). Catalog still works and shows no cost.
4. As A, in Catalog cards and in Catalog list: no **New** button anywhere (US2.AS4, EC-4, SC-003).
5. As C, Catalog cards: **New** visible; click: the standard new-product form opens; fill the name, save: stay in the
   form (US2.AS1-3). Open the app, click New: two clicks (SC-002). Switch to list view: **New** also visible and
   works the same. The stock "New" button does not appear a second time.
6. Create two products: price 0 and price 25 (Goods, Can be Sold). Catalog cards: 0 shows no price, badges stay on the
   right, card heights equal; 25 shows as before (US3.AS1, AS5, EC-3, FR-009). List: blank cell, row aligned
   (US3.AS2). Product pages: header price absent for 0, present for 25 (US3.AS3). Sales tab still shows 0.00; Purchase
   tab untouched (US3.AS4, FR-007). A free product and an unpriced one look the same (EC-2).
7. Thai language user: "Products", "Catalog", "New" labels in Thai.
