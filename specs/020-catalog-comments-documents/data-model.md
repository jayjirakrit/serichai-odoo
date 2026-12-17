# Data Model: Catalog Documents, Change Log and Mobile Product Page

No new model, stored field, table, group, ACL or record rule. No migration. One computed, non-stored field `catalog_photo_filename` (CR-3). After the change requests (CR-4) the computed `catalog_price_incl_tax`, `catalog_cost_incl_tax`, `catalog_margin` no longer exist.

## Reused entities

| Entity (model) | Owner | Used fields | Notes |
|---|---|---|---|
| Product (`product.template`) | core `product` | `name`, `image_1920`, `image_1024`, `description` (Html, translate; "Internal Notes" / catalog "Specification"), `product_document_ids` (O2M → `product.document`, inverse `res_id`, domain `res_model = product.template`), `message_ids` (`mail.thread`); ours: `catalog_photo_filename` (Char, computed, not stored; `name`, `image_1920` → `<name>.<ext>`, `/` → `-`, blank → `image`, extension sniffed from the bytes, default `png`) | `write` overridden inline for the Internal Notes log |
| Document (`product.document`) | core `product` | `name`, `mimetype`, `write_date`, `datas` (list columns, CR-1) | read/displayed only; **not inherited or overridden** (Gate 2) |
| Change-log entry (`mail.message`) | core `mail` | see below | created through `_message_log` |

## Change-log entry (`mail.message`)

| Field | Value |
|---|---|
| `model` / `res_id` | `product.template` / the product |
| `message_type` | `notification` |
| `subtype_id` | `mail.mt_note` (internal) |
| `is_internal` | True |
| `author_id` | acting user's partner |
| `date` | creation time (who/when) |
| `body` | `<p>Internal Notes updated</p>` (translated in the acting user's language); never the notes text |
| `partner_ids`, notifications | none; no `mail.notification` / `mail.mail` row |

## Rules

| Rule | Spec |
|---|---|
| One "Internal Notes updated" per product whose stored `description` differs after `write`; both empty (`is_html_empty`) = no change; clearing = change; creation not logged | FR-008, EC-2, EC-6 |
| Logged whatever screen or API made the write (model-level override) | FR-009 |
| Entry is an internal note created without notification | FR-010, FR-011 |
| Document changes (add, remove, archive, restore, rename) are not logged | FR-008, EC-7 |
| Documents are added and removed in the standard product form only; the catalog list is read-only (CR-2) | FR-006 |
| Rights unchanged: `product.document` read for `base.group_user`, CRUD for `product.group_product_manager`; `description`/`image_1920`/`product_document_ids` write for managers only (template ACL) | FR-002, FR-006 |
