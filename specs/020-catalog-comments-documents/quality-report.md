# Quality Report: 020 Catalog Documents, Change Log, Mobile Page

> **Note (after Gate 3):** this report reviewed the first build. It predates change requests CR-1..CR-5 (spec.md, end); findings about the kanban cards, the duplicated manager node, the grid `!important` and `.o_kanban_ghost` no longer apply because that code was removed. Post-change gate: 48 tests, 0 failed (also on a fresh DB without `purchase`).

**Verdict: PASS WITH NOTES**

## Acceptance criteria
| ID | Result | Evidence |
|----|--------|----------|
| FR-001/FR-006/US2.AS1,AS3,AS4 | met | views xml Documents page (two exclusive-groups nodes on `product_document_ids`); TC-011/012/013/016 |
| FR-002, US1.AS3 | met (server) | TC-010 |
| FR-003, FR-005, US1.AS1/2/5, EC-1/3/8 | met by reading, UI not tested (per user decision) | views xml Documents page; walkthrough T014 pending |
| FR-004, US1.AS4 | met | image_1920 binary node, `invisible="not image_1920"`; TC-015; test_product_catalog photo test |
| FR-007 | met | no code touches history attachments |
| FR-008..FR-011, NFR-001, SC-001/002 | met | product_template.py write/_catalog_log; TC-001..009; no chatter added to the form |
| FR-012/FR-013, US4, SC-003/004 | partial, unverified | media query in catalog.scss (<992px only, desktop untouched); no browser check (T014 pending) |
| NFR-002 | met | core ACL, TC-011..013 |
| NFR-003 | met | th.po 6 new entries, plausible Thai (เอกสาร, ดาวน์โหลด, ลบ, เปิดลิงก์, อัปเดตบันทึกภายในแล้ว); .pot already has the strings |

## Test traceability (test-design TC-001..016)
All 16 exist, non-skipped, assert real outcomes, use real ORM/ACL (nothing faked):
TC-001..009 `tests/test_catalog_change_log.py::test_tc_001..009`; TC-010..016 `tests/test_catalog_documents_access.py::test_tc_010..016`. No P1 scenario without a passing test (server parts); UI scenarios are covered by the walkthrough only, by user decision (test-design §7).

## Gates
- Backend gate (`-u serichai_product_catalog --test-tags /serichai_product_catalog`) -> pass, 60 tests, 0 failed, 0 error (re-run by reviewer after the code-review fixes, --http-port=8079). Unrelated log line: module `ai_chat_assistant` not loaded in the test DB.
- SCSS: libsass compile reported OK by engineer; assets built during the gate run without error.
- Constraints: no override of `product.document`/`ir.attachment` (models/ only touches `product.template`); no JS added; SCSS uses only `var(--primary)`, no hex/rgb, no `.text-primary`; classes prefixed `o_serichai_product_catalog_`.

## Delta re-check (post code-review fixes)
- `catalog_photo_filename` (models/product_template.py:32-47): non-stored computed Char, no `groups`, so plain users read it (asserted in `test_extra_photo_download_filename`, as plain user and on a `new()` record); only name/image_1920 used, no sudo, no leak. View still validates (module upgrade loaded, 60 tests green); filename node is `invisible="1"`.
- "Open link" anchor limited to http/https/ftp via regex in both card copies (views xml:279, :304): met, blocks `javascript:` URLs.
- `.o_kanban_ghost { display: none }` added in catalog.scss (:59, :254): CSS only, no hex/rgb found.
- Gate 2 still holds: models/ touches only `product.template`; no JS (static/src has only scss); CSS variables only.

## Known deviation
`test_product_catalog.py::test_get_view_photo_editable_per_role` edited: acceptable. T005 adds a second `image_1920` node; the test now selects by widget and still asserts manager editable photo, plain user no image widget, plus the readonly download node. Intent preserved, not weakened.

## Findings
### Minor
1. views/product_template_views.xml (Documents page) · backend · QWeb kanban expressions use Python-style `and`/`or` and `.startsWith` in `t-set`; correctness only verifiable in a browser (T014). Not exercised by any test. Check on a product with an image and a PDF.
2. views/product_template_views.xml · backend · the kanban card template is duplicated in the two exclusive-groups nodes (manager and non-manager); drift risk. Acceptable by design (same pattern as `description`).
3. static/src/scss/catalog.scss:~250 · frontend · `display: grid !important` on `.o_kanban_renderer`; works but overrides the flex kanban layout, check no side effect (T014).
4. `docs/ai-architecture.html` is untracked and unrelated to this feature; keep out of the commit.
5. T014 (walkthrough) and T015 (CLAUDE.md) still open; serichai-db upgrade not done.
6. th.po and .pot both contain all 6 new msgids (checked); no action.

### Security
No issues. Write access to documents and notes is enforced by core ACL (TC-011..014). `_catalog_log` uses `_message_log` (sudo message creation) only after `super().write()` passed access checks; the body is a fixed translated string, with no user text (no injection, no old/new notes leaked). No new dependency, no controller, no PII.
