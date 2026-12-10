# Quality Report: Executive-Friendly Project Summary Email

Scope: `full`, then `integration` (delta) after review fixes · Base: `8983dd7` plus uncommitted and untracked changes

## Verdict: PASS WITH NOTES

The gate passes and every P1 scenario has a passing test. There are no critical or major findings. One accepted open
risk remains (translated template). T015 (real send, link click, real mail clients) has not been run.

## Acceptance criteria

Paths are relative to `serichai-odoo/serichai_project_ai/`. TC numbers refer to `tests/test_summary_*.py`; all passed.

| ID | Status | Evidence |
|----|--------|----------|
| US1.AS1 | met | TC-030; `data/mail_template_data.xml:12-58` |
| US1.AS2 | met | TC-031; `models/project_project.py:21,189` |
| US1.AS3 | met | TC-003, TC-033; `models/project_project.py:99-111` |
| US1.AS4 | met | TC-004; `models/project_project.py:112-115` |
| US1.AS5 | met | TC-006, TC-034 |
| US1.AS6 | met | TC-002, TC-034; `data/mail_template_data.xml:46-55` |
| US1.AS7 | partial | TC-036 checks the absolute link; opening it after sign-in is not walked (T015) |
| US1.AS8 | met | TC-007, TC-035 |
| US2.AS1 | met | TC-020, TC-021; `models/project_project.py:191-193` |
| US2.AS2 | met | TC-021 (all addresses in To header and envelope); mail client behaviour pending T015 |
| US2.AS3 | met | TC-022 |
| US2.AS4 | met | TC-023 |
| US3.AS1 | met | TC-040; `views/project_project_views.xml:8-12`; core `date` sits in the Project Manager / Planned Date group |
| US3.AS2 | met | TC-041 |
| US3.AS3 | met | TC-041 |
| US3.AS4 | met | TC-042 |
| US3.AS5 | met | TC-038 (no field or schema change); old-name rename is a manual SQL step, not tested |
| EC-1 | met | TC-007, TC-035 |
| EC-2 | met | TC-008, TC-033 |
| EC-3 | met | TC-005 |
| EC-4 | partial | needs a real relay (T015) |
| EC-5 | met | TC-002, TC-009 |
| EC-6 | met | TC-005 |
| EC-7 | met | TC-010 |
| EC-8 | met | TC-037 (description); Confidential marker not exercised here, and `OVERVIEW_FIELDS` does not read that field |
| EC-9 | met | TC-024, TC-025 |
| FR-001, FR-002 | met | TC-020 to TC-026 |
| FR-003, FR-004 | met | TC-040 to TC-042 |
| FR-005 | met | TC-038 |
| FR-006 | met | TC-030, TC-032, TC-038; see the accepted risk for a translated template; footer wording changed (see Deviations) |
| FR-007 to FR-012 | met | TC-001 to TC-010, TC-033 to TC-035 |
| FR-013, FR-016 | met | TC-037 |
| FR-014 | met | TC-036 |
| FR-015, FR-017 | met | TC-030, TC-031; template text read in full; subject unchanged |
| NFR-001 | partial | sample body rendered at 360 px with `wkhtmltoimage` reads well; real phone mail apps pending T015 |
| SC-001, SC-004, SC-006 | met | TC-020, TC-001, TC-037 |
| SC-003 | met | TC-006, TC-034 |
| SC-005 | met | TC-040, TC-041 |
| SC-002 | not verifiable | business check after release |

Test traceability: every TC in `test-design.md` (TC-001 to TC-010, TC-020 to TC-026, TC-030 to TC-038, TC-040 to
TC-042) has a test that asserts its "Then". None is skipped, and fakes stay within the section 2 limits.
Added after the first review, outside the TC list: `test_portal_user_rejected` and `test_cron_isolates_one_failure`
(guards for spec 015 rules, `tests/test_summary_delivery.py`) and `test_footer_without_task_list_check`
(`tests/test_summary_email.py`). All three passed.

## Gates

- `odoo-bin ... -d serichai-test-012 -u serichai_project_ai --test-enable --test-tags /serichai_project_ai` → pass
  (0 failed, 0 errors of 33 tests). Re-run in this review after the fixes.
- Post-migration `19.0.1.1.0`: module is at `19.0.1.1.0` in the test database; TC-038 runs the script.
- T001 check: `serichai_project_ai` is `installed` and no old-name module row remains (`serichai-test-012`).
- Frontend gates: not applicable (no `**/static/**` change). Cross-area contract and gateway checks: not applicable.
- Template stored in `serichai-test-012`: the removed footer phrase is absent and the AI warning is still there.
- Files outside every area: `CLAUDE.md` (workspace root) now documents the gate with `-u`; this closes the earlier
  finding about `-i` running 0 tests.
- Extra probe (rolled back): display names containing a comma, quote, backslash, Thai text or an address do not add or
  drop envelope recipients.

## Findings

### Critical

None.

### Major

None.

### Minor

None open.

## Accepted open risk

- `serichai-odoo/serichai_project_ai/migrations/19.0.1.1.0/post-migration.py:5-9` · backend · minor · The user decided
  not to fix this. The migration replaces only the `en_US` value of the translatable `body_html`. In a rolled-back probe,
  a `th_TH` value survived. The old body reads `s['data']`, which the send no longer provides, so a send rendered in
  that language would fail (FR-006). This applies only if the target database holds a translated copy of the template,
  for example from an edit in the Thai UI. `serichai-db` was not checked.

## Deviations

- Footer: the phrase `โปรดตรวจสอบกับรายการงาน` was removed (`data/mail_template_data.xml:57`), approved by the user.
  `design.md` §4.1 ("footer row unchanged"), the contract's "Layout" section ("unchanged footer") and `spec.md` Out of
  Scope (footer disclaimer about AI) still describe the old footer.
- The migration version stays `19.0.1.1.0`, so a database already upgraded to it does not reload the footer change on
  `-u`. The engineer re-ran the migration on `serichai-test-012`.

## Not run

T015 / `quickstart.md` sections 3 and 4: browser walkthrough, real send through the relay, To header kept by the relay,
bounce, phone mail app and link sign-in. These need the user's approval and mailboxes. `serichai-db` was not touched.
