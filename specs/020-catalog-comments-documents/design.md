# Design: Catalog Documents, Change Log and Mobile Product Page

Spec: `spec.md` · Plan: `plan.md` · Contracts: `contracts/*.md` · Tests: `test-design.md`

Gate 2 applied: the backend is one `write` override (Internal Notes log); document logging and every
override of `product.document` / `ir.attachment` were removed from scope.

## 1. Approach

Everything stays in `serichai_product_catalog`, native views + SCSS, no JavaScript. The Documents tab is the
core `product_document_ids` One2many (product-level documents only) shown as an inline kanban whose cards are
plain links (`/web/image`, `/web/content`); SCSS turns one record set into an image gallery followed by a file
list. Add/remove use the native x2many controls for managers; the core `product.document` ACL is the control and
is not modified. The main photo gets a readonly `binary` download node. The only server change is
`product.template.write`, which posts a silent "Internal Notes updated" note through `_message_log` when the
notes really change, from any screen. One media query, scoped to the catalog form, stacks the page below
992 px. Untouched: core, MuK, `product.document`, `ir.attachment`, history attachments, catalog cards/list, the
task Products tab.

## 2. Key decisions

| Decision | Choice | Why / trade-off |
|----------|--------|-----------------|
| Gallery/lightbox | kanban cards + `<a target="_blank">` to `/web/image/<att>` | No JS (module rule, R1); new-tab view instead of core FileViewer |
| Gallery vs list | one kanban, `:has()` + `order` + full-width rows in SCSS | One field, one source of truth (R5) |
| Manager vs others | two `product_document_ids` nodes, exclusive `groups` | Same pattern as `description` (012); ACL is the control |
| Tab content | product-level documents (`product_document_ids`) | Gate 2 decision (FR-001, EC-8) |
| Document logging | none; no override of `product.document` / `ir.attachment` | Gate 2 decision (FR-008, EC-7) |
| Notes log hook point | `product.template.write` | Covers catalog, standard form and RPC (FR-009) |
| Silent entry | `_message_log` (mt_note, no notify step) | FR-011 by construction (R4) |
| Notes change test | compare stored value after `super()`, `is_html_empty` on both | Editor round-trips do not log (EC-2) |
| Photo download | readonly `binary` widget, `filename="name"` | Native download of the original `image_1920` (R6) |
| Mobile | single `@media (max-width: 991.98px)` inside `.o_serichai_product_catalog_form` | Desktop and other screens unchanged (FR-013) |

## 3. Flow

```text
Notes (catalog Specification or standard Internal Notes): web_save → product.template.write({'description'})
  → old value kept → super() → stored value differs? → _catalog_log("Internal Notes updated")
  → _message_log: internal note, author = user, no notification
Same notes saved again / editor round-trip → stored value equal → no entry
Non-manager save or RPC → AccessError in super() → nothing written, no entry
Add document (manager, catalog tab): Add → standard product.document dialog → Save product
  → write({'product_document_ids': [Command.create(...)]}) → core create, no log
Remove: card delete → Save → Command.delete → core unlink, no log
```

## 4. Key files

| Requirements | Key files (New / Modified) |
|--------------|----------------------------|
| FR-008, FR-009, FR-010, FR-011, EC-2, EC-6, EC-7 | `models/product_template.py` (Modified) |
| FR-001..FR-006, FR-010, EC-1, EC-3, EC-4, EC-8 | `views/product_template_views.xml` (Modified) |
| FR-003, FR-012, FR-013 | `static/src/scss/catalog.scss` (Modified) |
| NFR-003 | `i18n/th.po`, `i18n/serichai_product_catalog.pot` (Modified) |

Paths are relative to `serichai-odoo/serichai_product_catalog/`.

### 4.1 backend
#### models/product_template.py — Modified — FR-008, FR-009, FR-010, FR-011
**Before** (`models/product_template.py:1-4`)
```python
from odoo import api, fields, models


class ProductTemplate(models.Model):
```
**After**
```python
from markupsafe import Markup

from odoo import api, fields, models
from odoo.tools import is_html_empty


def _notes_differ(old, new):
    """Internal Notes really changed (EC-2, EC-6): both empty = unchanged."""
    if is_html_empty(old) and is_html_empty(new):
        return False
    return (old or '') != (new or '')


class ProductTemplate(models.Model):
    …  # existing fields and computes unchanged

    def write(self, vals):
        if 'description' not in vals:
            return super().write(vals)
        before = {tmpl.id: tmpl.description for tmpl in self}
        res = super().write(vals)
        for tmpl in self:
            if _notes_differ(before[tmpl.id], tmpl.description):
                tmpl._catalog_log(self.env._("Internal Notes updated"))
        return res

    def _catalog_log(self, text):
        """Silent history entry (FR-010, FR-011): internal note, no notification.
        _message_log creates the message as sudo by design; it is only called
        after super().write() passed the ORM access checks."""
        self.ensure_one()
        self._message_log(body=Markup('<p>%s</p>') % text)
```
**Change**: logs one entry per template whose stored notes changed; old/new text never in the body.
**Tests**: TC-001, TC-002, TC-003, TC-004, TC-005, TC-006, TC-007, TC-008, TC-009, TC-014

#### views/product_template_views.xml — Modified — FR-004, EC-3 (photo download)
**Before** (`views/product_template_views.xml:126-130`)
```xml
                        <field name="image_1024" widget="image" readonly="1"
                               class="o_serichai_product_catalog_hero_img"
                               groups="!product.group_product_manager"
                               options="{'img_class': 'object-fit-contain'}"/>
                        <h3 class="mt-3 mb-1"><field name="name" readonly="1"/></h3>
```
**After**
```xml
                        <field name="image_1024" widget="image" readonly="1"
                               class="o_serichai_product_catalog_hero_img"
                               groups="!product.group_product_manager"
                               options="{'img_class': 'object-fit-contain'}"/>
                        <!-- Original full-size photo for every user (FR-004) -->
                        <field name="image_1920" widget="binary" readonly="1"
                               filename="name" invisible="not image_1920"
                               class="o_serichai_product_catalog_photo_download"/>
                        <h3 class="mt-3 mb-1"><field name="name" readonly="1"/></h3>
```
**Change**: one readonly binary node; download goes to `/web/content` (contract §2).
**Tests**: TC-015 (server read access only; display is walkthrough)

#### views/product_template_views.xml — Modified — FR-001..FR-003, FR-005, FR-006, EC-1, EC-8 (Documents page)
**Before** (`views/product_template_views.xml:252-254`)
```xml
                            <field name="description_purchase" readonly="1" placeholder="No purchase description"/>
                        </page>
                    </notebook>
```
**After**
```xml
                            <field name="description_purchase" readonly="1" placeholder="No purchase description"/>
                        </page>
                        <page name="documents" string="Documents">
                            <div class="text-muted" invisible="product_document_ids">No documents yet.</div>
                            <field name="product_document_ids" class="o_serichai_product_catalog_docs"
                                   groups="product.group_product_manager"
                                   context="{'default_res_model': 'product.template'}">
                                <kanban can_open="0">
                                    <field name="ir_attachment_id"/>
                                    <field name="mimetype"/>
                                    <field name="type"/>
                                    <field name="url"/>
                                    <templates>
                                        <t t-name="card" class="p-0">
                                            <t t-set="att" t-value="record.ir_attachment_id.raw_value"/>
                                            <t t-set="is_image" t-value="record.type.raw_value === 'binary' and (record.mimetype.raw_value or '').startsWith('image/')"/>
                                            <div t-attf-class="d-flex align-items-center gap-2 p-2 #{is_image ? 'o_serichai_product_catalog_doc_image' : 'o_serichai_product_catalog_doc_file'}">
                                                <a t-if="is_image" t-attf-href="/web/image/#{att}" target="_blank">
                                                    <img t-attf-src="/web/image/#{att}/300x300" t-att-alt="record.name.value" class="w-100 object-fit-cover"/>
                                                </a>
                                                <span t-else="" class="o_image" t-att-data-mimetype="record.mimetype.value"/>
                                                <field name="name" class="text-truncate flex-grow-1"/>
                                                <a t-if="record.type.raw_value === 'url'" t-att-href="record.url.raw_value" target="_blank" class="fa fa-external-link" aria-label="Open link"/>
                                                <a t-else="" t-attf-href="/web/content/#{att}?download=true" download="" class="fa fa-download" aria-label="Download" title="Download"/>
                                                <a type="delete" class="fa fa-trash-o text-danger" aria-label="Remove" title="Remove"/>
                                            </div>
                                        </t>
                                    </templates>
                                </kanban>
                            </field>
                        </page>
                    </notebook>
```
- The second node, for `!product.group_product_manager`, is the same with `readonly="1"`, no `context` and
  no `type="delete"` link.

**Change**: tab shows the product-level documents; add/remove only in the managers' node; no chatter added (FR-010).
**Tests**: TC-010, TC-011, TC-012, TC-013, TC-016 (core rights the tab relies on; rendering is walkthrough)

### 4.2 frontend

#### static/src/scss/catalog.scss — Modified — FR-003, FR-012, FR-013
**Before** (`static/src/scss/catalog.scss:288-294`)
```scss
@media (max-width: 575.98px) {
    .o_serichai_product_catalog_form {
        .o_serichai_product_catalog_tech th {
            width: 6rem;
        }
    }
}
```
**After**
```scss
.o_serichai_product_catalog_form {
    // Documents: images first as tiles, other files as full-width rows.
    .o_serichai_product_catalog_docs .o_kanban_renderer {
        display: grid !important;
        grid-template-columns: repeat(auto-fill, minmax(8rem, 1fr));
        gap: .5rem;

        .o_kanban_record:has(.o_serichai_product_catalog_doc_file) {
            order: 1;
            grid-column: 1 / -1;
        }
    }

    // Download icon over the photo; text kept for screen readers only.
    .o_serichai_product_catalog_photo_download a {
        font-size: 0;

        .fa {
            font-size: 1rem;
            color: var(--primary);
        }
    }

    // Phone and tablet: photo and key info above the tabs (FR-012).
    @media (max-width: 991.98px) {
        .o_serichai_product_catalog_layout {
            grid-template-columns: minmax(0, 1fr);
        }

        .o_serichai_product_catalog_side {
            position: static;
        }

        .o_serichai_product_catalog_hero_img {
            height: 220px;
        }

        .o_notebook .nav {
            flex-wrap: wrap;
        }
    }
}

@media (max-width: 575.98px) {   // unchanged block kept
    …
}
```
**Change**: new rules only under `.o_serichai_product_catalog_form`; nothing above 992 px changes except the
new Documents tab and photo icon.
**Tests**: none in code (UI, user decision); quickstart steps 5-7.


### 4.3 Config & infra

#### __manifest__.py — Modified
**Before**
```text
'version': '19.0.1.3.0',
```
**After**
```text
'version': '19.0.1.4.0',
```
No `data`/`assets`/`depends` change (`mail` comes with `product`); `models/__init__.py` unchanged. Thai:
"Documents", "No documents yet.", "Download", "Remove", "Open link", "Internal Notes updated" (NFR-003).

## 5. Data & contracts touched

- [contracts/catalog-product-page-ui.md](./contracts/catalog-product-page-ui.md) (catalog form delta)
- [contracts/product-change-log-api.md](./contracts/product-change-log-api.md) (Internal Notes entry)
- [data-model.md](./data-model.md): no schema change; `mail.message` entries.

## 6. Risks, gaps & mismatches

- Translation-dialog edits of Internal Notes (`update_field_translations`) bypass `write`: not logged.
- Log text is stored in the acting user's language.
- `:has()` needs a current browser (all supported ones have it); older browsers show files mixed with images.
- Adding is one file per dialog from the catalog; bulk upload stays in the standard Documents screen. The
  **Add** dialog is the standard `product.document` form (type/url fields visible).
- History attachments (FR-007, EC-5): in Odoo 19 only the chatter paperclip turns a file into a document;
  composer files stay message attachments. Unchanged by this feature (research R8).
- Check branch: the `serichai-odoo` repo was on `main`, not `020-catalog-comments-documents`, at planning time.

## 7. Open questions

None.
