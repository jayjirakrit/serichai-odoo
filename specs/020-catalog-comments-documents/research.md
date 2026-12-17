# Research: Catalog Documents, Change Log and Mobile Product Page

> **Amended after Gate 3 (CR-1..CR-5).** R1 and R5 (kanban gallery, manager Add/delete, SCSS grid with `:has()`) describe the first build and are superseded: the Documents tab is a plain read-only `<list no_open="1">` without Documents SCSS (CR-1, CR-2). R6 (photo download) now uses `filename="catalog_photo_filename"` (CR-3). Sales/Purchase, cost and margin are removed (CR-4). The other findings still hold.

No "NEEDS CLARIFICATION" was left in the Technical Context. Each item records a decision, verified in the
vendored Odoo 19 source unless noted. Requirements are cited by the final spec IDs (FR-001..FR-013, EC-1..EC-8).

Gate 2 decisions applied here: document add/remove (and archive/restore) is **not** logged; no code inherits
`product.document` or `ir.attachment`; the catalog tab shows product-level documents only; history
attachments keep the standard Odoo 19 behaviour.

## R1. Gallery, larger view, downloads and upload without JavaScript

- **Decision**: render `product.template.product_document_ids` (core One2many, inverse `res_id`, domain
  `res_model = product.template`) as an inline `<kanban>` in a new **Documents** page. Card markup uses plain
  links: thumbnail `<img src="/web/image/<attachment_id>/300x300">` inside `<a href="/web/image/<attachment_id>"
  target="_blank">` (larger view), and `<a href="/web/content/<attachment_id>?download=true" download="">`
  (original file). URL documents link to their `url`. SCSS splits the one record set into gallery and list
  (R5). Managers get the native x2many **Add** (opens the standard `product.document` form dialog, file upload
  field `datas`) and a `type="delete"` link.
- **Why**: native, follows the module's "No JavaScript" rule and the constitution ("prefer native views").
  `KanbanRecord` ignores card clicks on `<a>` (`CANCEL_GLOBAL_CLICK`, `web/.../kanban_record.js:30`), so links
  work inside cards. Core's `product_document_kanban` uses the same download URL.
- **Alternatives rejected**:
  - Core `FileViewer` lightbox (`product_documents_kanban` JS record): needs a JS `js_class`; x2many subviews
    cannot take `js_class`. Opening the image in a new tab satisfies the "larger view" scenario on desktop and
    phone.
  - `many2many_binary` widget: works on an `ir.attachment` m2m, not on `product.document`; removing a file
    would not delete the document.
  - Smart button to the standard Documents kanban: not a tab (FR-001, FR-003).
- **Trade-off**: adding is one file per dialog (Add → choose file → Save → Save product). Multi-file upload stays
  in the standard Documents screen.

## R2. Which documents the tab shows

- **Finding**: the standard Documents smart button uses `_get_product_document_domain()` = product-level
  **plus** variant (`product.product`) documents; `product_document_ids` holds only product-level ones. In
  `serichai-db`: 32 documents, all product-level; 0 variant documents.
- **Decision (Gate 2, FR-001, EC-8)**: product-level documents only (`product_document_ids`), editable natively.

## R3. Internal Notes change detection

- **Decision**: override `product.template.write`; when `description` is in `vals`, keep the old value per
  record, call `super()`, then compare with the stored value. Both empty (`tools.is_html_empty`: `False`, `''`,
  `<p><br></p>`) = no change; otherwise any string difference = change (clearing included). One entry per
  changed product.
- **Why**: the web client sends only dirty fields, but an HTML editor round-trip can resend equal content; the
  server comparison guarantees "no change, no entry". Comparing after `super()` uses the sanitized stored value.
  Writes through `product.product` reach this override via the inherited-field inverse (tested, TC-005). The
  override is on the model, so the catalog, the standard form and RPC are all covered (FR-009).
- **Not covered**: translation-dialog edits (`update_field_translations`) do not call `write` and are not
  logged. Creation with a description is not a change.
- **Rejected**: `tracking=True` on `description`: tracking stores old/new values, which the spec forbids.

## R4. Silent log entries

- **Decision**: `record._message_log(body=Markup('<p>%s</p>') % text)` on the product template.
- **Why**: `_message_log_batch` (`mail/models/mail_thread.py:2919`) creates the message as sudo with
  `message_type='notification'`, `subtype mail.mt_note`, `is_internal=True` and **no notification step**:
  followers get nothing (FR-011). Author = `env.user.partner_id` (`_message_compute_author`), the real user (who).
  Shown in the standard form's chatter only; the catalog form has no chatter.
- **Safety (constitution III)**: logged only after `super().write()` succeeded; an `AccessError` there means no
  entry. Text from `self.env._()`, stored in the acting user's language (NFR-003).

## R5. Gallery and list from one kanban (SCSS)

- **Decision**: each card wraps its content in `o_serichai_product_catalog_doc_image` or `..._doc_file` (QWeb:
  `type == 'binary'` and `mimetype` starts with `image/`). SCSS turns the inline renderer into a grid
  (`repeat(auto-fill, minmax(8rem, 1fr))`); `.o_kanban_record:has(.o_serichai_product_catalog_doc_file)` gets
  `order: 1; grid-column: 1 / -1`, so images come first as tiles and files follow as full-width rows.
- **Why**: one field, one source of truth. `:has()` is supported by current Chrome, Safari and Firefox.

## R6. Main-photo download

- **Decision**: `<field name="image_1920" widget="binary" readonly="1" filename="name"
  invisible="not image_1920"/>` in the side column. The readonly binary widget renders a download link
  (`web/.../binary_field.xml`) calling `/web/content` with model/id/field: original full size, any user with
  read access (FR-004). `ir.binary` appends the extension from the mimetype (`base/models/ir_binary.py:160`).
  SCSS overlays it on the photo and hides the link text visually.
- **Rejected**: an `<a>` with the record id in `href`: form arch cannot interpolate the id without JS.

## R7. Responsive layout

- **Decision**: one `@media (max-width: 991.98px)` block inside `.o_serichai_product_catalog_form`: single
  column, side not sticky, smaller hero, notebook tabs wrap, tables keep their own `overflow-x: auto`. Rules
  ≥ 992 px untouched, and no selector outside the catalog form changes (FR-012, FR-013).

## R8. Rights and standard document behaviour (unchanged, relied on)

- `product.document` ACL (`product/security/ir.model.access.csv:34-35`): `base.group_user` read; managers CRUD.
  `product.template` write is managers only, so the tab's x2many commands fail for others too (FR-006).
- `/product/document/upload` returns early when the user lacks write on the product (core).
- History attachments: core `product/models/ir_attachment.py` turns attachments **created** on a product
  (no `res_field`) into documents. In Odoo 19 the chatter paperclip (attachment box) uploads that way; a file
  added in the message composer is uploaded as pending (`res_model = mail.compose.message`,
  `mail/static/src/core/common/attachment_upload_service.js:178`) and moved by `write` at post time
  (`mail_thread.py:2443`), so it does not become a document. Kept as standard (Gate 2); no code and no test of
  ours changes or asserts it (FR-007, EC-5).
