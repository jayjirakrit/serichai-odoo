# API Contract: Product change log (Internal Notes, silent history entry)

New behaviour of an existing ORM method (area `backend`, `serichai_product_catalog`,
`models/product_template.py`). No new route or public method. Consumers call the unchanged standard methods
(web client `web_save` from the catalog form or the standard product form, RPC/JSON-2); the entries are read by
the standard product form chatter. The log is written inline in `product.template.write` (no helper method, CR-5). Document changes produce no entry (FR-008, EC-7); `product.document` and
`ir.attachment` behave exactly as in core.

Naming and error conventions: Odoo 19 ORM; errors are `odoo.exceptions.AccessError` (transaction rolled back,
so no entry is kept).

## `product.template.write(vals)` with `description` in `vals`

FR-008, FR-009, EC-2, EC-6.

| Condition (per product, old vs stored new value) | Entry |
|---|---|
| differs (including cleared to empty) | one `Internal Notes updated` |
| equal, or both empty (`is_html_empty`) | none |
| `vals` without `description` | none (method behaves as core) |
| `create(...)` with a description | none |
| written through `product.product.write` | one entry on the variant's product template |

The body never contains the old or new text.

## Entry shape (`mail.message`, created by `mail.thread._message_log`)

FR-010, FR-011.

```json
{
  "model": "product.template", "res_id": 42,
  "message_type": "notification", "subtype_id": "mail.mt_note", "is_internal": true,
  "author_id": "<acting user's partner>", "body": "<p>Internal Notes updated</p>",
  "partner_ids": [], "notification_ids": []
}
```

No follower, partner or user is notified; no `mail.mail` is queued.

## Errors

| Error case id | Condition | Result |
|---|---|---|
| `template_write_denied` | user without `product.group_product_manager` writes `description` | `AccessError`; notes unchanged, no entry |

## Consumer usage

- **frontend** (Odoo web client, no code of ours): catalog form (Specification) and standard form (Internal
  Notes) save through `web_save`; `AccessError` shown as the standard dialog. Entries appear in the standard
  product form chatter only; the catalog form has no chatter (FR-010).
