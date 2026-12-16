# Quality Report: 018 Catalog Menu, New Product, Zero-Price Hiding

**Verdict: PASS WITH NOTES** (T016 browser walkthrough still open for the human; it covers the P1 "not in code" items US1.AS2/FR-002/SC-004 and the display-only items).

## Acceptance criteria / TC traceability
| ID | Result | Evidence |
|---|---|---|
| TC-001 (US1.AS1, FR-003) | met | test_catalog_access.py test_every_internal_user_sees_products_entry |
| TC-002 | met | test_portal_user_sees_no_catalog_menu (uses with_user(portal).sudo(): reported deviation, asserts the Then; sudo keeps env.user so group filtering is the user's) |
| TC-003 | met | test_plain_user_reads_but_cannot_change_products (search by action domain, create/write/unlink AccessError, no change) |
| TC-004 | met | test_catalog_action_works_for_plain_user |
| TC-005 | met | test_module_defines_no_new_permission |
| TC-010 | met | test_catalog_new_product.py test_new_action_creates_standard_product |
| TC-011 | met | test_non_manager_cannot_create (plain, purchase, stock) |
| TC-012 | met | test_manager_can_create_and_write |
| TC-020 | partial | test_prices_returned_unchanged: asserts list_price 0.0 / 25.0, but requests catalog_price_incl_tax without asserting it |
| TC-021 | partial | test_cost_and_margin_unchanged: standard_price, margin and plain-user AccessError asserted; catalog_cost_incl_tax is compared with itself (tautology) |
| TC-030 / TC-031 | met | test_product_catalog.py (child menu assertion adapted, whole suite passes) |
| FR-001 menu shape, FR-005 New (target current), FR-006-009 zero-price hiding | met by diff reading (not covered by code tests, per test-design §7); walkthrough T016 pending |

## Gates
- `cd odoo && ../.venv/bin/python3 odoo-bin --addons-path=addons,../muk_web_theme,../serichai-odoo -d serichai-test-012 -u serichai_product_catalog --test-enable --test-tags /serichai_product_catalog --stop-after-init` → pass (0 failed, 0 errors, 34 tests; perf test skipped by pre-existing CATALOG_PERF switch, not a TC).

## Findings
- minor · backend · tests/test_catalog_new_product.py (TC-021) · `catalog_cost_incl_tax` asserted against itself, not against stored cost (5.0 with tax-incl. rule) · TC-021 Then · assert an independent expected value.
- minor · backend · tests/test_catalog_new_product.py (TC-020) · `catalog_price_incl_tax` requested but not asserted · TC-020 Then · assert it is unchanged for 0.0 and 25.0.
- minor · backend · views/product_template_views.xml menus · parent menu cleared with a separate `ir.ui.menu` record; fine, but relies on upgrade ordering; confirmed working by gate on an upgraded DB.
- note · out of feature · untracked `docs/ai-architecture.html` in repo is unrelated to 018; keep out of its commit.

Security: no new groups/ACL/rules (TC-005); New button gated by `product.group_product_manager` and backed by the model ACL (TC-011); no cost/margin exposure added; no JS, no new dependency; menus use `base.group_user`. Cost visible in standard Products for plain users accepted (R8). Constitution/contract conformance: no deviations found; the action placed at top of the views file is a harmless ordering choice.
