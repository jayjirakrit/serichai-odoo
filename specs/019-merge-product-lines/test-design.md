# Test Design: Merge Task Product Lines into the Product Catalog

Spec: `spec.md` · Design: `design.md` · Contracts: none

**User decision: no new tests.** The 11 existing Products-tab tests (4 classes) of feature 017 (`serichai_project_product/tests/test_product_line.py`) move unchanged into the Catalog. No new test case, no new reference test. TC-IDs below are the IDs already in the docstrings of the existing tests; tests without a TC-ID in their docstring are identified by method name.

## 1. Strategy

| Area | Framework / gate | Levels | Coverage target | Location & naming |
|---|---|---|---|---|
| backend | Odoo `TransactionCase`, tags `post_install, -at_install`; `cd odoo && ../.venv/bin/python3 odoo-bin --addons-path=addons,../muk_web_theme,../serichai-odoo -d serichai-test-012 -u serichai_product_catalog --test-enable --test-tags /serichai_product_catalog --stop-after-init` (`-i` for a fresh DB) | existing integration tests only | existing tests keep passing, with the 3 Catalog test files | `serichai_product_catalog/tests/test_product_line.py` |

## 2. Moved test files

| File | Classes | Change when moved |
|---|---|---|
| `tests/test_product_line.py` (from `serichai_project_product/tests/`) | `ProductLineCommon` (fixture), `TestProductLineModel`, `TestProductLineOpen`, `TestProductLineView`, `TestProductLineSecurity` | none (only full xml ids and `post_install` tags are used, so no import or tag edit) |
| `tests/__init__.py` | | add `from . import test_product_line` |

The 3 existing Catalog files (`test_product_catalog.py`, `test_catalog_access.py`, `test_catalog_new_product.py`) are not edited.

## 3. Coverage matrix

| Spec item | Priority | Existing TC / test | Layer |
|---|---|---|---|
| US1.AS1 (tab labels, position, behavior), SC-001 | P1 | TC-040, TC-041, TC-043 (`test_tab_layout`) | view |
| US1.AS2 (add/change/remove, open product page), FR-001 | P1 | TC-001..TC-017 (`test_defaults_and_unit`, `test_quantity_rules`, `test_product_rules`, `test_lines_lifecycle`), TC-042 (`test_form_row_defaults`), TC-030, TC-031, TC-034 (`test_opens_catalog`), TC-032 (`test_no_catalog_access`) | model, view |
| US1.AS3 (portal refused) | P1 | TC-021 (`test_tc_021_portal_refused`) | security |
| NFR-001 (access, no cost data) | P1 | TC-020 (`test_tc_020_internal_user_full_crud`), TC-021, TC-033, TC-035 (`test_no_cost_exposed`) | security |
| US2.AS1, FR-004 (Catalog alone provides the tab) | P2 | the moved tests run on a DB where only the Catalog (+ dependencies) is installed (`-i` gate) | integration |
| FR-005, SC-003 (other behavior unchanged) | P1 | the 3 existing Catalog test files still pass | all |
| SC-004 (existing checks carry over, none new) | P1 | the 11 tests of `test_product_line.py` pass after the merge; no new test written | all |

## 4. Test cases

No new test cases. The moved ones are listed in section 3 by existing ID/method name.

## 5. Unit test implementation per layer

Not applicable: no test code is written.

## 6. Test data & mocking

Unchanged: the existing fixtures in `ProductLineCommon` (users, project, task, goods, service, archived product).

## 7. Not tested in code

| Spec item | Reason | Covered by |
|---|---|---|
| US2.AS2, US2.AS3, FR-002, EC-1 (depends on `project`, not `mrp`; `account` dropped, still installed via `purchase`) | Manifest property | Quickstart (fresh DB install) |
| US2.AS4, FR-003 (old addon not installed nor available) | Apps-list state | Quickstart verify (Apps list) |
| EC-2 (Catalog installed or upgraded where the old addon never existed) | Needs a DB without it | Quickstart |
| FR-006, FR-007 (spec 017 kept, docs updated) | Documentation | Review of the diff |
| SC-002 (one package fewer) | Repository state | Review of the diff (old directory gone) |

## 8. Open questions

None.
