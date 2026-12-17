# Test Design: Catalog Documents, Change Log and Mobile Product Page

Spec: `spec.md` · Design: `design.md` · Contracts: `contracts/*.md`

**User decisions**: tests cover server-side business logic only. There are no UI/view-rendering tests and no
frontend (Hoot/tour) layer; visual scenarios are listed in §7 and checked by the quickstart walkthrough. This
overrides "every P1 scenario gets a TC" for purely visual scenarios. Gate 2 removed document logging and every
override of `product.document` / `ir.attachment`.

The access tests (§4.1.2) cover core behaviour that this feature changes no code for. They stay small because
the Documents tab relies on it: managers-only add/remove (FR-006, NFR-002, SC-005) and read for all (FR-002).
Constitution IV asks for explicit positive and negative tests of the access restrictions a feature depends on.
No test claims that files attached in the history become documents (FR-007).

> **Amended after Gate 3 (CR-1..CR-5).** TC ids below stay as the design record. The tests were refactored to
> business logic only and no longer carry TC ids in their names; section 4.0 maps each TC to the current test
> method. TCs for behaviour removed by change request are marked "removed by change request". Current gate:
> 48 tests, 0 failed (also on a fresh DB without `purchase`).

## 1. Strategy

| Area | Framework / gate | Levels | Coverage target | Location & naming |
|------|------------------|--------|-----------------|-------------------|
| backend | Odoo `TransactionCase`, `@tagged('post_install', '-at_install')`; `cd odoo && ../.venv/bin/python3 odoo-bin --addons-path=addons,../muk_web_theme,../serichai-odoo -d serichai-test-012 -u serichai_product_catalog --test-enable --stop-after-init --test-tags /serichai_product_catalog` | integration (real ORM, real ACL, real `mail`) | every branch of the new `product_template.write` (inline log); every contract error case | `serichai_product_catalog/tests/test_catalog_*.py`, descriptive method names without TC ids (CR-5) |
| frontend | none (user decision) | — | — | — |

## 2. Layers

| Area | Layer | Source files | Level | Fakes | Test file pattern | Follow |
|------|-------|--------------|-------|-------|-------------------|--------|
| backend | model (change log) | `models/product_template.py` | integration | nothing; SMTP never reached (log only, no `mail.mail` expected) | `tests/test_product_template.py` | `tests/test_product_template.py` (users in `setUpClass`) |
| backend | security (rights) | core `product.document` / `product.template` ACL used by `views/product_template_views.xml` | integration | nothing | `tests/test_product_document.py` | `tests/test_product_template.py` (`assertRaises(AccessError)`) |

## 3. Coverage matrix

| Spec item | Priority | TC-IDs | Layer | Area |
|-----------|----------|--------|-------|------|
| US1.AS3 (download = read access) | P1 | TC-010 | security | backend |
| US1.AS4 (main photo, read access) | P1 | TC-015 | security | backend |
| US1.AS5 (server part: no rights) | P1 | TC-011, TC-012, TC-013 | security | backend |
| ~~US2.AS1~~ (removed by change request, CR-2), US2.AS3 | P2 | TC-016 (adjusted: core manager rights, standard path) | security | backend |
| US2.AS4 | P2 | TC-011, TC-012, TC-013 | security | backend |
| US3.AS1 | P2 | TC-001 | model | backend |
| US3.AS2 | P2 | TC-002, TC-003 | model | backend |
| US3.AS3 | P2 | TC-005 (model-level hook; any screen) | model | backend |
| US3.AS4 | P2 | TC-008 | model | backend |
| FR-001 (product-level documents, both places in sync) | P1 | TC-016 | security | backend |
| FR-002 | P1 | TC-010 | security | backend |
| FR-004 | P1 | TC-015 | security | backend |
| FR-006, NFR-002, SC-005, EC-4 | P1 | TC-011, TC-012, TC-013 | security | backend |
| FR-008, EC-2, EC-6 | P2 | TC-001..TC-004, TC-006, TC-007, TC-014 | model, security | backend |
| FR-008 (no entry for document changes), EC-7 | P2 | TC-009 | model | backend |
| FR-009 | P2 | TC-005 | model | backend |
| FR-010 (entry in standard history) | P2 | TC-001, TC-008 | model | backend |
| FR-011, SC-002 | P2 | TC-008 | model | backend |
| NFR-001, SC-001 (who and when) | P2 | TC-001 | model | backend |
| `product-change-log-api#template_write_denied` | Must | TC-014 | security | backend |
| `catalog-product-page-ui#docs_write_refused` | Must | TC-011, TC-012, TC-013 | security | backend |

## 4. Test cases

### 4.0 TC to current test method (CR-5)

| TC | Current test (`tests/`) | Status |
|----|-------------------------|--------|
| TC-001 | `test_product_template.py::test_change_logs_one_entry_without_text` | kept (author asserted; text/no old/new) |
| TC-002 | `test_unchanged_notes_not_logged` | kept |
| TC-003 | `test_empty_markup_equals_empty_notes` | kept |
| TC-004 | `test_clearing_notes_is_a_change` | kept |
| TC-005 | `test_variant_write_logs_on_template` | kept |
| TC-006 | `test_creation_not_logged` | kept |
| TC-007 | `test_batch_write_logs_only_changed_products` | kept |
| TC-008 | `test_entry_is_silent` | kept |
| TC-009 | `test_document_changes_not_logged` | kept |
| TC-010 | `test_product_document.py::test_internal_user_reads_documents_and_photo` | kept (also covers TC-015) |
| TC-011, TC-012, TC-013 | `test_internal_user_cannot_add_or_remove_documents` | merged into one test |
| TC-014 | `test_internal_user_cannot_change_notes` | kept |
| TC-015 | `test_internal_user_reads_documents_and_photo` | merged into TC-010 test |
| TC-016 | `test_manager_adds_and_removes_documents` | adjusted by CR-2: asserts only the core manager right on the standard path (create/delete through `product_document_ids`), no longer a catalog-tab flow |
| TC-017 (new, CR-3) | `test_product_template.py::test_photo_filename_keeps_extension` | new: `/` to `-`, extension from bytes, default `png`; blank name `image` is documented in the compute |
| gallery, larger view, link icon, empty-state (US1.AS2, FR-005) | none (UI walkthrough only) | removed by change request (CR-1) |
| manager add/remove from the catalog tab (US2.AS1/AS2) | none | removed by change request (CR-2) |
| cost, margin, tax-inclusive price, purchase filter/badge tests | removed from `test_product_template.py`, `test_product_template.py`, `test_product_template.py`, `test_product_line.py` | removed by change request (CR-4) |


Entry = `mail.message` on the product template with `message_type='notification'`, found by
`_catalog_entries(product)` (diff before/after the action).

### 4.1 backend

#### 4.1.1 model (change log)

##### `serichai_product_catalog/tests/test_product_template.py` — tests `models/product_template.py` — US3

| TC | Spec | Scenario | Given | When | Then | Priority |
|----|------|----------|-------|------|------|----------|
| TC-001 | US3.AS1, FR-008, FR-010, NFR-001 | Notes changed | product with notes `<p>Old</p>` | manager writes `<p>New</p>` | exactly 1 entry on the product, body text "Internal Notes updated", body contains neither "Old" nor "New", `author_id` = manager partner, `date` set | Must |
| TC-002 | US3.AS2, EC-2 | Same notes saved | notes `<p>Same</p>` | manager writes `<p>Same</p>` | 0 entries | Must |
| TC-003 | US3.AS2, EC-2 | Empty to empty | notes False | manager writes `<p><br></p>` | 0 entries | Should |
| TC-004 | EC-6 | Notes cleared | notes `<p>Old</p>` | manager writes False | 1 "Internal Notes updated" entry | Must |
| TC-005 | US3.AS3, FR-009 | Written via variant model | product with notes and a `product.product` | manager writes `description` on the `product.product` | 1 entry on the template; 0 on the variant | Should |
| TC-006 | FR-008 | Creation | — | manager creates a product with notes | 0 "Internal Notes updated" entries | Should |
| TC-007 | FR-008 | Batch write | 2 products, one already has the new value | manager writes the value on both | 1 entry on the changed one, 0 on the other | Should |
| TC-008 | US3.AS4, FR-011, SC-002 | Silent | product followed by an internal user and an external partner | manager changes the notes | 1 entry with `subtype_id = mail.mt_note`, `is_internal`, no `partner_ids`, no `notification_ids`; no new `mail.mail` | Must |
| TC-009 | FR-008, EC-7 | Document changes not logged | product | manager creates, renames, archives and unlinks a `product.document` on it | 0 "Internal Notes updated" entries; no entry added by this module | Should |

#### 4.1.2 security (rights)

##### `serichai_product_catalog/tests/test_product_document.py` — tests core ACL as used by `views/product_template_views.xml` — US1, US2

| TC | Spec | Scenario | Given | When | Then | Priority |
|----|------|----------|-------|------|------|----------|
| TC-010 | FR-002, US1.AS3 | Plain user reads documents | product with an image and a PDF document | plain user reads `product_document_ids`, `name`, `mimetype` and the attachment `raw` | values returned, `raw` equals the uploaded bytes | Must |
| TC-011 | FR-006, EC-4, US2.AS4 | Plain user cannot add | product | plain user calls `product.document.create` | `AccessError`; no document | Must |
| TC-012 | FR-006, EC-4, US2.AS4 | Plain user cannot remove | product with a document | plain user calls `unlink` | `AccessError`; document kept | Must |
| TC-013 | FR-006, US2.AS4 | Plain user, catalog tab commands | product with a document | plain user writes `product_document_ids` with `Command.create` and with `Command.delete` | `AccessError` both times; documents unchanged | Must |
| TC-014 | FR-008, template_write_denied | Plain user cannot change notes | product with notes | plain user writes `description` | `AccessError`; notes unchanged; 0 entries | Must |
| TC-015 | FR-004, US1.AS4 | Main photo readable | product with `image_1920` | plain user reads `image_1920` | original bytes returned | Should |
| TC-016 | FR-001, US2.AS3 (CR-2: core manager right only) | Manager adds/removes through `product_document_ids` (positive; standard path, no catalog tab flow) | product | manager writes `product_document_ids: [Command.create({name, raw, res_model: 'product.template'})]` | document exists and is found by `_get_product_document_domain()` (standard Documents); `Command.delete` removes it from both | Must |

## 5. Unit test implementation per layer

### 5.1 backend · model (change log) — TC-001 (first-build sketch; current code uses the names in 4.0)

Follows: `tests/test_product_template.py`

```python
@tagged('post_install', '-at_install')
class TestCatalogChangeLog(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.manager = new_test_user(
            cls.env, 'log_manager',
            groups='base.group_user,product.group_product_manager')
        cls.product = cls.env['product.template'].create(
            {'name': 'Log P', 'description': '<p>Old</p>'})

    def _catalog_entries(self, product):
        return product.message_ids.filtered(
            lambda m: m.message_type == 'notification')

    def test_change_logs_one_entry_without_text(self):  # was test_tc_001_...
        before = self._catalog_entries(self.product)
        self.product.with_user(self.manager).write({'description': '<p>New</p>'})
        entries = self._catalog_entries(self.product) - before
        self.assertEqual(len(entries), 1)
        self.assertIn('Internal Notes updated', entries.body)
        self.assertNotIn('Old', entries.body)
        self.assertNotIn('New', entries.body)
        self.assertEqual(entries.author_id, self.manager.partner_id)
```

**Shape**: real users via `new_test_user`, act with `with_user`, filter the product's log entries; descriptive method names (no TC id, CR-5).

### 5.2 backend · security (rights) — TC-011

Follows: `tests/test_product_template.py::test_plain_user_reads_but_cannot_change_products`

```python
    def test_internal_user_cannot_add_or_remove_documents(self):  # was test_tc_011_..., merged with TC-012/013
        Document = self.env['product.document'].with_user(self.plain_user)
        with self.assertRaises(AccessError):
            Document.create({
                'name': 'nope.pdf', 'raw': b'%PDF-1.4',
                'res_model': 'product.template', 'res_id': self.product.id,
            })
        self.assertFalse(self.product.product_document_ids)
```

**Shape**: `assertRaises(AccessError)`, then assert state unchanged with the superuser env.

## 6. Test data & mocking

| Data set | Description | Source | Used by |
|----------|-------------|--------|---------|
| users | manager (`base.group_user` + `product.group_product_manager`), plain (`base.group_user`) | `new_test_user` in `setUpClass` | all |
| product | template `Log P` with notes; its `product.product` | `setUpClass` | TC-001..TC-016 |
| documents | `spec.pdf` (`raw=b'%PDF-1.4'`), `photo.png` (1x1 PNG) | created per test | TC-009..TC-013, TC-016 |
| followers | internal user + external partner subscribed with `message_subscribe` | TC-008 | TC-008 |

| Dependency | Strategy | Layers | Rationale |
|------------|----------|--------|-----------|
| ORM, ACL, `mail` | real | both | the behaviour under test is ACL and message creation |
| SMTP | not reached | model | `_message_log` queues nothing; TC-008 asserts no `mail.mail` |
| HTTP routes (`/web/content`, `/web/image`, `/product/document/upload`) | not called | — | core code; their ORM effect is reproduced by direct `read`/`create` (TC-010, TC-015) |

## 7. Not tested in code

| Spec item | Reason | Covered by |
|-----------|--------|------------|
| US1.AS1, FR-003 (plain list, columns, non-clickable rows, download button; US1.AS2 gallery/larger view removed by change request CR-1) | UI check — out of test scope by user decision; verified by manual walkthrough (quickstart.md) | quickstart §2 |
| US1.AS4 display, FR-004 icon, EC-3 (no icon without photo) | UI check — out of test scope by user decision; verified by manual walkthrough (quickstart.md) | quickstart §2 |
| US1.AS5 (no add/remove controls for anyone, CR-2), EC-1 (empty list; FR-005 removed by change request) | UI check — out of test scope by user decision; verified by manual walkthrough (quickstart.md) | quickstart §2, §3 |
| US2.AS1, US2.AS2 (manage from the tab) | removed by change request (CR-2); managers use the standard form, core rights in TC-016 | quickstart §3 |
| US3.AS5, FR-010 (no history area on the catalog page) | UI check — out of test scope by user decision; verified by manual walkthrough (quickstart.md) | quickstart §4 |
| EC-8 (variant documents not shown) | UI check — out of test scope by user decision; verified by manual walkthrough (quickstart.md); follows from using `product_document_ids` | quickstart §3 |
| FR-014 (only Specification and Documents tabs, no purchase dependency) | verified on a fresh DB without `purchase` (CR-4) and by walkthrough | quickstart §2 |
| US4.AS1..AS5, FR-012, FR-013, SC-003, SC-004 (phone/tablet/desktop layout) | UI check — out of test scope by user decision; verified by manual walkthrough (quickstart.md) | quickstart §5-7 |
| FR-007, EC-5 (history attachments) | Standard Odoo behaviour, no code of ours; no claim tested | quickstart §4 (observe only) |
| NFR-003 (Thai wording) | Translation file content | quickstart §4 |

## 8. Open questions

None.
