# Design: Catalog Documents, Change Log and Mobile Product Page

Spec: `spec.md` · Plan: `plan.md` · Contracts: `contracts/*.md` · Tests: `test-design.md`

Gate 2 applied: the backend is one `write` override (Internal Notes log); document logging and every
override of `product.document` / `ir.attachment` were removed from scope.

**Amended after Gate 3 (CR-1..CR-5, spec.md end).** This file now describes the code as built and approved: a plain read-only Documents list, no manager node, photo download with a computed file name, no Sales/Purchase, inline log in `write`. The first-build kanban/gallery design is not kept.

## 1. Approach

Everything stays in `serichai_product_catalog`, native views + SCSS, no JavaScript. The Documents tab is the
core `product_document_ids` One2many (product-level documents only) shown read-only as a plain
`<list no_open="1">` (File name, File Type, Updated, Download); rows are not clickable and there is no add or
remove: managers use the standard product form, whose `product.document` ACL is the control and is not
modified. The main photo gets a readonly `binary` download node named by the computed
`catalog_photo_filename`. The page keeps two tabs (Specification, Documents); Sales/Purchase, cost, margin and
the `purchase` dependency are gone. The only other server change is `product.template.write`, which posts a
silent "Internal Notes updated" note through `_message_log`, inline, when the notes really change, from any
screen. One media query, scoped to the catalog form, stacks the page below 992 px. Untouched: core, MuK,
`product.document`, `ir.attachment`, history attachments, catalog cards/list, the task Products tab.

## 2. Key decisions

| Decision | Choice | Why / trade-off |
|----------|--------|-----------------|
| Documents tab | read-only `<list no_open="1">`, columns `name`, `mimetype`, `write_date` (date), `datas` (binary download) | CR-1: nothing opens by accident, one action, no JS, no SCSS |
| Manager vs others | one readonly node for everyone; managers edit documents in the standard form | CR-2: single node, ACL stays the real control |
| Tab content | product-level documents (`product_document_ids`) | Gate 2 decision (FR-001, EC-8) |
| Document logging | none; no override of `product.document` / `ir.attachment` | Gate 2 decision (FR-008, EC-7) |
| Notes log hook point | `product.template.write` | Covers catalog, standard form and RPC (FR-009) |
| Silent entry | `_message_log` (mt_note, no notify step), written inline in `write` | FR-011 by construction (R4); no helper methods (CR-5) |
| Notes change test | compare stored value after `super()`, `is_html_empty` on both | Editor round-trips do not log (EC-2) |
| Photo download | readonly `binary` widget, `filename="catalog_photo_filename"` (computed, not stored) | Original `image_1920`, readable name and right extension (CR-3, R6) |
| Page content | Specification and Documents tabs only; `depends = ['product', 'project']` | CR-4: Sales/Purchase unused, no cost/margin, `purchase` dropped |
| Mobile | single `@media (max-width: 991.98px)` inside `.o_serichai_product_catalog_form` | Desktop and other screens unchanged (FR-013) |

## 3. Flow

```text
Notes (catalog Specification or standard Internal Notes): web_save → product.template.write({'description'})
  → old value kept → super() → stored value differs (both empty = same)? → _message_log("Internal Notes updated")
  → internal note, author = user, no notification
Same notes saved again / editor round-trip → stored value equal → no entry
Non-manager save or RPC → AccessError in super() → nothing written, no entry
Documents: the catalog tab only lists; add/remove happens in the standard product form (core ACL), no log.
```

## 4. Key files

| Requirements | Key files (New / Modified) |
|--------------|----------------------------|
| FR-008, FR-009, FR-010, FR-011, EC-2, EC-6, EC-7 | `models/product_template.py` (Modified) |
| FR-001..FR-004, FR-006, FR-010, FR-014, EC-3, EC-4, EC-8, EC-9 | `views/product_template_views.xml`, `models/product_template.py` (Modified) |
| FR-004, FR-012, FR-013 | `static/src/scss/catalog.scss` (Modified) |
| NFR-003 | `i18n/th.po`, `i18n/serichai_product_catalog.pot` (Modified) |

Paths are relative to `serichai-odoo/serichai_product_catalog/`.

### 4.1 backend
#### models/product_template.py — Modified — FR-004, FR-008..FR-011 (CR-3, CR-5)
```python
PHOTO_EXTENSIONS = {'image/png': 'png', 'image/jpeg': 'jpg', 'image/gif': 'gif',
                    'image/webp': 'webp', 'image/svg+xml': 'svg'}

catalog_photo_filename = fields.Char(compute='_compute_catalog_photo_filename')

@api.depends('name', 'image_1920')
def _compute_catalog_photo_filename(self):
    for product in self:
        extension = 'png'
        if product.image_1920:
            head = base64.b64decode(product.image_1920[:512] + b'==')
            extension = PHOTO_EXTENSIONS.get(guess_mimetype(head), 'png')
        name = (product.name or '').replace('/', '-').strip() or 'image'
        product.catalog_photo_filename = f'{name}.{extension}'

def write(self, vals):
    if 'description' not in vals:
        return super().write(vals)
    notes_before = {product.id: product.description for product in self}
    res = super().write(vals)
    for product in self:
        old, new = notes_before[product.id], product.description
        both_empty = is_html_empty(old) and is_html_empty(new)
        if not both_empty and (old or '') != (new or ''):
            # Silent entry: no old/new text, nobody notified.
            product._message_log(body=Markup('<p>%s</p>') % self.env._("Internal Notes updated"))
    return res
```
**Change**: one entry per template whose stored notes changed (inline, no helper); old/new text never in the
body; computed photo file name. `_message_log` runs as sudo by core design, only after `super().write()` passed
the ACL.
**Tests**: `test_product_template.py` (10 tests, incl. photo file name), `test_product_document.py` (4)

#### views/product_template_views.xml — Modified — FR-001..FR-004, FR-014 (CR-1..CR-4)
```xml
<field name="image_1920" widget="binary" readonly="1"
       filename="catalog_photo_filename" invisible="not image_1920"
       class="o_serichai_product_catalog_photo_download"/>
<field name="catalog_photo_filename" invisible="1"/>
...
<page name="documents" string="Documents">
    <field name="product_document_ids" class="o_serichai_product_catalog_docs" readonly="1">
        <list no_open="1">
            <field name="name"/>
            <field name="mimetype" string="File Type"/>
            <field name="write_date" string="Updated" widget="date"/>
            <field name="datas" string="Download" widget="binary" readonly="1"/>
        </list>
    </field>
</page>
```
**Change**: the notebook has the Specification and Documents pages only; the Sales and Purchase pages, the
"Can be Purchased" filter, the Purchase badge, `purchase_ok` fields and the computed price/cost/margin fields
are removed. No chatter (FR-010).
**Tests**: rights the tab relies on in `test_product_document.py`; rendering by the quickstart walkthrough.

### 4.2 frontend

#### static/src/scss/catalog.scss — Modified — FR-004, FR-012, FR-013
```scss
.o_serichai_product_catalog_form {
    // Download icon over the photo; text kept for screen readers only.
    .o_serichai_product_catalog_photo_download a {
        font-size: 0;
        .fa { font-size: 1rem; color: var(--primary); }
    }

    @media (max-width: 991.98px) {   // phone and tablet (FR-012)
        .o_serichai_product_catalog_layout { grid-template-columns: minmax(0, 1fr); }
        .o_serichai_product_catalog_side { position: static; }
        .o_serichai_product_catalog_hero_img { height: 220px; }
        .o_notebook .nav { flex-wrap: wrap; }
    }
}
```
**Change**: no Documents rules (no grid, no ghost-card rule); only the photo icon and the <992 px rules, nested
in `.o_serichai_product_catalog_form`. The existing `<576 px` block is unchanged.
**Tests**: none in code (UI); quickstart steps 5-7.

### 4.3 Config & infra

#### __manifest__.py — Modified
`'version': '19.0.1.4.0'`; `'depends': ['product', 'project']` (`purchase` removed, CR-4); `data`/`assets`
unchanged. Thai: "Documents", "Download", "Internal Notes updated" (NFR-003).

## 5. Data & contracts touched

- [contracts/catalog-product-page-ui.md](./contracts/catalog-product-page-ui.md) (catalog form delta)
- [contracts/product-change-log-api.md](./contracts/product-change-log-api.md) (Internal Notes entry)
- [data-model.md](./data-model.md): no schema change; `mail.message` entries.

## 6. Risks, gaps & mismatches

- Translation-dialog edits of Internal Notes (`update_field_translations`) bypass `write`: not logged.
- Log text is stored in the acting user's language.
- Documents are added and removed only in the standard product form (CR-2); the catalog list is read-only.
- History attachments (FR-007, EC-5): in Odoo 19 only the chatter paperclip turns a file into a document;
  composer files stay message attachments. Unchanged by this feature (research R8).
- Check branch: the `serichai-odoo` repo was on `main`, not `020-catalog-comments-documents`, at planning time.

## 7. Open questions

None.
