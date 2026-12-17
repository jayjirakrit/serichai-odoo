# UI Contract Delta: Catalog product page (Documents list, photo download, mobile)

Extends the catalog form `serichai_product_catalog.product_catalog_view_form` of `specs/012-product-catalog`.
Provider: area `backend` (`views/product_template_views.xml`). Consumers: Odoo web client (no code of ours) and
area `frontend` (`static/src/scss/catalog.scss`, through the CSS class hooks below). Anything not listed is
unchanged; the form still has no chatter (FR-010). The tab shows product-level documents only
(`product_document_ids`; variant documents are not shown, FR-001, EC-8), and no code of ours changes
`product.document` or `ir.attachment`.

**Amended by change requests CR-1..CR-4 (after Gate 3).** The kanban/gallery, the manager editable node and the
empty-state text of the first version are gone; the Sales and Purchase pages are removed. The page has two tabs:
Specification and Documents.

Naming and error conventions: Odoo 19 (fields/URLs below are the public interface; server errors are Odoo
`AccessError` dialogs).

## 1. Documents page (CR-1, CR-2)

`<page name="documents" string="Documents">`, the last page of the notebook.

| Node | Groups | Mode | Subview |
|---|---|---|---|
| `product_document_ids` | none (all internal users) | `readonly="1"`; no add, no delete | `<list no_open="1">` |

List columns: `name` (File name), `mimetype` (File Type), `write_date` (Updated, `widget="date"`), `datas`
(Download, `widget="binary"`, readonly: download button for files only).

Rows are not clickable (`no_open="1"`); the download button is the only action (FR-003). No empty-state text, no
thumbnail, no larger view, no link icon, no kanban, no menu. Documents are added and removed in the standard
product form (standard Documents), not here (CR-2).

| Error case id | Condition | Result |
|---|---|---|
| `docs_write_refused` | non-manager forces add/delete through the standard path (RPC `web_save` with `product_document_ids` commands, `product.document.create/unlink`, `/product/document/upload`) | `AccessError` (ACL); upload route returns nothing; documents unchanged (FR-006, EC-4) |
| `download_no_read` | user without read access on the product (portal/public) | `/web/content` 403/404 (core) |

## 2. Main-photo download (CR-3)

`<field name="image_1920" widget="binary" readonly="1" filename="catalog_photo_filename"
invisible="not image_1920" class="o_serichai_product_catalog_photo_download"/>` plus a hidden
`catalog_photo_filename` node, all users, inside the side column after the photo nodes. Click downloads the
original image (`/web/content`, `download=true`) named `<product name>.<ext>`.

`catalog_photo_filename` (Char, computed, not stored, depends on `name`, `image_1920`): `/` in the name becomes
`-`, blank name becomes `image`, extension sniffed from the image bytes (png, jpg, gif, webp, svg), default `png`.
No photo -> node invisible (EC-3).

## 3. CSS class hooks (provider XML -> frontend SCSS)

| Class | On | Used for |
|---|---|---|
| `o_serichai_product_catalog_photo_download` | photo download node | download icon only (text hidden) |
| existing `o_serichai_product_catalog_form/_layout/_side/_main/_hero_img` | unchanged | stacked below 992 px (FR-012) |

The Documents classes (`_docs`, `_doc_image`, `_doc_file`) no longer exist. Breakpoint: `max-width: 991.98px` =
phone and tablet; >= 992 px renders as before (FR-013).

## Consumer usage

- **backend** `views/product_template_views.xml`: declares all nodes above.
- **frontend** `static/src/scss/catalog.scss`: the photo icon rule and the <992 px rules, nested in
  `.o_serichai_product_catalog_form`.
- Web client: renders the list and binary download, evaluates `invisible`, shows server `AccessError` as a dialog.
