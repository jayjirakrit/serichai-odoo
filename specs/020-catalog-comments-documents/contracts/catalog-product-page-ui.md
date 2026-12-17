# UI Contract Delta: Catalog product page (Documents tab, photo download, mobile)

Extends the catalog form `serichai_product_catalog.product_catalog_view_form` of `specs/012-product-catalog`
(no earlier contract file; 018's `catalog-menu-ui.md` covers menus only). Provider: area `backend`
(`views/product_template_views.xml`). Consumers: Odoo web client (no code of ours) and area `frontend`
(`static/src/scss/catalog.scss`, through the CSS class hooks below). Anything not listed is unchanged; the form
still has no chatter (FR-010). The tab shows product-level documents only (`product_document_ids`; variant
documents are not shown, FR-001, EC-8), and no code of ours changes `product.document` or `ir.attachment`.

Naming and error conventions: Odoo 19 (fields/URLs below are the public interface; server errors are Odoo
`AccessError` dialogs).

## 1. Documents page

`<page name="documents" string="Documents">`, after `purchase` in the notebook.

| Node | Groups | Mode | Subview |
|---|---|---|---|
| `product_document_ids` | `product.group_product_manager` | editable: x2many **Add** (standard `product.document` form dialog, context `default_res_model='product.template'`) and card delete link (`type="delete"`) | inline `<kanban can_open="0">` |
| `product_document_ids` | `!product.group_product_manager` | `readonly="1"`, no add/delete | same kanban without the delete link |
| empty-state `<div>` | all | `invisible="product_document_ids"` | text "No documents yet." (EC-1); managers also have **Add** |

Kanban fields read by the cards (must be in the arch): `ir_attachment_id`, `name`, `mimetype`, `type`, `url`.

Card links (FR-003):

| Card | Element | URL |
|---|---|---|
| image (`type == 'binary'` and `mimetype` starts with `image/`) | thumbnail, opens larger view in a new tab | `<img src="/web/image/{ir_attachment_id}/300x300">` inside `<a href="/web/image/{ir_attachment_id}" target="_blank">` |
| any binary | download icon (`fa-download`, `aria-label="Download"`) | `/web/content/{ir_attachment_id}?download=true` |
| `type == 'url'` | link icon | `{url}`, `target="_blank"` |

| Error case id | Condition | Result |
|---|---|---|
| `docs_write_refused` | non-manager forces add/delete (RPC `web_save` with `product_document_ids` commands, `product.document.create/unlink`, `/product/document/upload`) | `AccessError` (ACL); upload route returns nothing; documents unchanged (FR-006, EC-4) |
| `download_no_read` | user without read access on the product (portal/public) | `/web/content` / `/web/image` 403/404 (core) |

## 2. Main-photo download

`<field name="image_1920" widget="binary" readonly="1" filename="name" invisible="not image_1920"
class="o_serichai_product_catalog_photo_download"/>`, all users, inside the side column after the photo nodes.
Click → `/web/content` (model `product.template`, field `image_1920`, `download=true`): original image, file name
`<product name>.<ext>` (FR-004). No photo → node invisible (EC-3).

## 3. CSS class hooks (provider XML → frontend SCSS)

| Class | On | Used for |
|---|---|---|
| `o_serichai_product_catalog_docs` | both `product_document_ids` nodes | grid container |
| `o_serichai_product_catalog_doc_image` | card body of image documents | gallery tile |
| `o_serichai_product_catalog_doc_file` | card body of other documents | full-width list row, ordered after images |
| `o_serichai_product_catalog_photo_download` | photo download node | overlay icon on the photo |
| existing `o_serichai_product_catalog_form/_layout/_side/_main/_hero_img` | unchanged | stacked below 992 px (FR-012) |

Breakpoint: `max-width: 991.98px` = phone and tablet; ≥ 992 px renders exactly as before (FR-013).

## Consumer usage

- **backend** `views/product_template_views.xml`: declares all nodes above.
- **frontend** `static/src/scss/catalog.scss`: styles only the classes listed; every rule nested in
  `.o_serichai_product_catalog_form`.
- Web client: strips nodes by `groups`, evaluates `invisible`, saves x2many commands with the product
  (`web_save`), shows server `AccessError` as a dialog.
