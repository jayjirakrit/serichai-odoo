# Quality Report: 019 Merge Product Lines into the Catalog

**Verdict: PASS WITH NOTES** (scope: full, mode: fresh, area: backend)

## Acceptance criteria

| ID | Result | Evidence |
|---|---|---|
| US1.AS1 (tab labels, position) | met | `views/project_task_views.xml` (byte-identical move); `test_tab_layout` (TC-040/041/043) |
| US1.AS2 (add/change/remove, open product) | met | `test_defaults_and_unit`, `test_quantity_rules`, `test_product_rules`, `test_lines_lifecycle`, `test_form_row_defaults` (TC-042), `test_opens_catalog`, `test_no_catalog_access`, `test_no_cost_exposed` |
| US1.AS3 (portal refused) | met | `test_tc_021_portal_refused`; ACL csv has no portal row |
| US2.AS1 / FR-004 (Catalog alone) | met | manifest `depends: product, purchase, project`; engineer fresh `-i` run on serichai-test-019: 43 tests pass (reported, not re-run) |
| US2.AS2 / EC-1 / FR-002 (Project required, no mrp) | met | `__manifest__.py`; engineer check: project installed, mrp not |
| US2.AS3 (no Manufacturing) | met | no `mrp` dependency |
| US2.AS4 / FR-003 / SC-002 (old package gone) | met | `serichai_project_product/` absent on disk; git shows all 9 files deleted; engineer reports state uninstalled in both DBs |
| EC-2 (-u where old addon never existed) | met | gate run with `-u` on serichai-test-012 passes |
| FR-001 / FR-005 / NFR-001 | met | models, view, ACL are verbatim moves (`action_open_catalog` has no cost data, read-access check kept); no other addon touched (`serichai_project_mo` and spec 017 show no diff) |
| FR-006 | met | spec 017 unchanged in git; CLAUDE.md and 019 docs point back to it |
| FR-007 | met | CLAUDE.md Catalog section has the Products tab bullet, "No new model/ACL" phrase removed, deps now `product, purchase, project`, old section deleted, stale test names gone |
| SC-004 | met | 11 tests in `tests/test_product_line.py`; no new test added |

## Test traceability (test-design.md section 3)

All TCs map to a passing test: TC-001..017 (4 model tests), TC-020 `test_tc_020_internal_user_full_crud`, TC-021 `test_tc_021_portal_refused`, TC-030/031/034 `test_opens_catalog`, TC-032 `test_no_catalog_access`, TC-033/035 `test_no_cost_exposed`, TC-040/041/043 `test_tab_layout`, TC-042 `test_form_row_defaults`. No P1 scenario without a passing test.

## Gates

- `-u serichai_product_catalog --test-enable --test-tags /serichai_product_catalog` on serichai-test-012 (http-port 8199), re-run by me: pass, 43 post-tests, 0 failures. Only log noise: ERROR "ai_chat_assistant not installable" (an unrelated addon in the addons path, present in the DB graph; not caused by this feature).
- Fresh-DB `-i` (serichai-test-019): engineer-reported pass, DB dropped, not re-run.
- T015 browser walkthrough: open (for the human).

## Findings

**Critical / Major: none.**

**Minor**
1. `serichai_product_catalog/tests/test_catalog_access.py` and `tests/test_product_catalog.py` · backend · Removal of `test_module_defines_no_new_permission` (TC-005) and `test_standard_product_views_untouched` leaves spec 012 FR-017 (stock product/sales/purchase/inventory screens and menus unchanged) and its "no new permission" rule without an automated guard. Accepted by user decision. The rationale holds only partly: the new task-form inheritance and the one ACL row are legitimate, but a narrowed version of the guard (no inheritance of product views; ACL only for the line model) would keep FR-017 protected. Also `specs/012-product-catalog/quality-report.md:24` and `tasks.md:91` still cite the removed test (historical record, no action needed).
2. `serichai_product_catalog/i18n/serichai_product_catalog.pot` · backend · tasks T007 asks to merge the new strings into the .pot too; it is gitignored so the change cannot be reviewed in the diff. No action beyond awareness.
3. Cosmetic: the `CATALOG` constant in the two edited test files is still used elsewhere, so no dead import. No dead references found.

## Dead-reference check

`grep serichai_project_product` outside `specs/`: only `CLAUDE.md:202` ("moved here from the removed `serichai_project_product`", intentional). None in the constitution, `tools/run`, README or docs. Remaining hits are inside specs/017 and specs/019 (historical).

## Security

No change in access surface: ACL `base.group_user` CRUD only, portal none; no cost or supplier data in the line or its action; no new dependency beyond Odoo core `project`. No secrets, uploads or injection paths added. Note (inherited from 017, out of scope): lines are not tied to the task's read/edit permissions, per the explicit 017 decision.

## Deviations

Matches design.md; the two removed tests (T008b) are the only deviation and are recorded in tasks.md.
