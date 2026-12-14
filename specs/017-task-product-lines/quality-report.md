# Quality report: 017 Task product lines (final code, simplified security)

**Verdict: PASS WITH NOTES** (one accepted risk, T019 browser walkthrough still open)

## Acceptance criteria

| ID | Result | Evidence |
|---|---|---|
| US1.AS1-AS5 (P1) | met | TC-001..006, TC-015, TC-017, TC-040, TC-042 pass |
| FR-001 Product tab | met | TC-040 |
| FR-002 only name/quantity/unit | met | TC-041 |
| FR-003 unit = product unit | met | TC-012 (related readonly) |
| FR-004 quantity >= 0, default 1 | met | TC-002, 005, 007, 008 + SQL constraint |
| FR-005 active goods only | met | TC-009, 010, 016, 043 |
| FR-006 internal CRUD, portal none | met | TC-020, TC-021; one ACL row, `base.group_user` 1/1/1/1 |
| FR-007 lines persist | met | TC-003, TC-015 |
| FR-008 duplicates allowed | met | TC-006 |
| FR-009/010 open button, any internal user | met | TC-030, TC-031 |
| FR-011 archived stays visible | met | TC-034 (and constraint runs only on product_id change) |
| FR-012 clear message without access | met | TC-032 |
| FR-013 independent of Finish Goods/MOs | met | TC-013 |
| NFR-001 no cost leak | met | TC-033, TC-035 |
| US3.AS1 (P2) | met | TC-020/021 |

Update: tests were consolidated to 11 (TC-IDs in docstrings; TC-013 dropped), gate 0 failed of 11. TC traceability: all 29 TCs in test-design.md (001-017, 020-021, 030-035, 040-043) are covered by the consolidated tests, no extras, none missing. Every P1 row of the matrix maps to a passing test.

## Gates

- `odoo-bin ... -d serichai-test-012 -u serichai_project_product --test-enable --test-tags /serichai_project_product --stop-after-init` -> pass: 29 tests, 0 failed, 0 errors (log line "0 failed, 0 error(s) of 29 tests").

## Consistency checks

- Spec, plan, research, design, data-model, contracts, quickstart, tasks and CLAUDE.md all state ACL-only security. No stale mention of the guard, read rule, `can_edit` flag or overrides remains. The only matches are explicit "removed / out of scope" statements (research.md:43-45, tasks.md T013-T015 marked superseded).
- Constitution: ACL file present (`security/ir.model.access.csv`), no `sudo()`, tests present, no new groups, no JavaScript. Manifest `data` lists the ACL and the view. Dependencies one-way (`project`, `product`, `serichai_product_catalog`).
- CLAUDE.md paragraph (lines 196-213) matches the code: tab, ACL only, row button, gate command, spec link, th.po.
- Contracts match code: field names, constraint, `action_open_catalog` UserError text and view xmlid.

## Findings

- **Minor** · backend · `/home/odoo/serichai-odoo/serichai-odoo/specs/017-task-product-lines/tasks.md` T019 · browser walkthrough not done (intentionally open). Row button, tab placement and Back-to-task behaviour are covered only by view/action tests, not a live check. Suggested: do the walkthrough before release.
- **Minor** · backend · `serichai_project_product/models/project_task_product_line.py` · `action_open_catalog` uses `has_access('read')`, so a Catalog-specific denial is covered only through a test `ir.rule`. Acceptable, no change needed.

## Accepted risk (user decision)

Lines follow only the model ACL. Any internal user can read, add, change and delete product lines of tasks they cannot read or edit, for example tasks outside their stage or project restrictions in `serichai_project_access`, or a user with the Task List Viewer role. Access via the line model ignores the task's record rules. Product data shown is the same as the Catalog already exposes. Accepted explicitly; not a finding.

## Security review

No injection, file handling, secrets or dependency concerns. No `sudo()`, no cost/supplier fields on the line (TC-035), the Catalog page enforces its own cost gating (TC-033). Portal users refused (TC-021).
