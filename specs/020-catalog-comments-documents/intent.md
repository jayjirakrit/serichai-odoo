# Intent Brief: Catalog Documents, Change Log and Mobile Product Page

> **Note (after Gate 3):** this brief is the original intent. Later change requests CR-1..CR-5 (spec.md, end) changed it: plain read-only documents list, no add/remove from the catalog, photo file name, Sales/Purchase removed. spec.md governs.

**Status**: Confirmed
**Date**: 2026-12-17
**Revised**: 2026-12-17. Comments removed from scope at Gate 1 (former User Story 1).
Gate 2: document added/removed logging removed from scope; catalog tab shows product-level
documents only; comment-attachment rule reworded to standard Odoo 19 behaviour.

## Problem & Value

The product Catalog is the place staff look at products, but today:

- One photo per product is not enough to show a product (angles, details, certificates,
  PDF catalogs), and the photo cannot be downloaded from the catalog.
- Nobody can tell who changed a product's Internal Notes (shown in the catalog as the
  Specification) or its documents, or when.
- The catalog product page was built for desktop. Staff can't use it comfortably on a
  phone or tablet, for example while visiting a customer.

Value: from the catalog, staff see all of a product's images and documents and download
them, including on a phone. Changes to the Internal Notes and documents become traceable.

## Actors & Roles

| Actor | Can | Cannot |
|---|---|---|
| Internal user (any employee) | View and download every document and the main photo; use the catalog product page on phone and tablet; see the change log in the standard product form's history | Add or remove documents from the catalog; edit Internal Notes or the main photo (unchanged from today) |
| Product manager | Everything an internal user can; add and remove documents directly from the catalog; edit Internal Notes and the main photo (as today) | Reorder documents in the catalog |

## Scope

**In (must-have)**
- A Documents tab on the catalog product page showing the product's standard Documents:
  images as a gallery, other files as a list, each with a download icon.
- Product managers can add and remove documents from that tab.
- A download icon on the main product photo (the main photo is not one of the Documents).
- A silent change log, in the product's standard history, for Internal Notes updates.
- Responsive layout for the catalog product page only, on phones (portrait) and tablets.

**In (nice-to-have)**
- None.

**Out**
- Comments on the catalog product page, and any history area on the catalog page.
  The change log is visible only in the standard product form's history.
- Any change to Odoo's standard comments, their notifications, or what happens to files
  attached to comments in the standard product form.
- Documents attached to individual product variants (the catalog tab shows product-level
  documents only).
- Restricted or confidential documents (every internal user sees every document).
- Reordering documents in the catalog.
- Logging changes to other product data (name, reference, price, cost, vendor data…).
- Logging document add, remove, archive, restore or rename (deferred: no change to how
  documents or attachments behave).
- Phone-optimized editing or uploading (it must work on a phone, but needs no special layout).
- Mobile changes to any other screen: catalog cards, catalog list, task Products tab and
  the rest are left as they are for now.

## Business Flow

1. **View documents**: A user opens a product in the catalog and opens the Documents tab.
   Images show as thumbnails and open larger when clicked. Other files show as a list.
   The user downloads any item with its download icon.
2. **Manage documents**: A product manager adds files to (or removes them from) the
   Documents tab. The same files appear under the product's standard Documents.
3. **Download main photo**: Any user clicks the download icon on the main photo and gets
   the original full-size image.
4. **Internal Notes change**: A product manager edits the Specification/Internal Notes and
   saves. The product's standard history quietly records that Internal Notes were
   updated, with who and when. Nobody is notified.
5. **Mobile**: On a phone or tablet, the catalog product page stacks the photo and key
   information above the tabs. Reading and the documents work comfortably. Other
   screens are unchanged.

## Business Rules

- BR-1: The catalog Documents tab shows the product's standard product-level Documents. A
  document added or removed in either place is reflected in both.
- BR-2: Every internal user can view and download every document of a product.
- BR-3: Only product managers can add or remove documents from the catalog Documents tab
  or the standard Documents. Standard Odoo behaviour for files attached in the standard
  product form's history is unchanged.
- BR-4: In the Documents tab, image files are shown as a gallery and other files as a
  list. Every item has a download icon.
- BR-5: The main product photo has a download icon that gives the original full-size
  image to every internal user.
- BR-6: Saving a change to Internal Notes adds a history entry saying Internal Notes were
  updated, with who and when. The old and new text are not shown.
- BR-7: (removed at Gate 2: document add/remove is not logged in this feature.)
- BR-8: Change-log entries are recorded in the product's standard history only and notify
  no one, followers included.
- BR-9: Changes are logged no matter which screen they were made from (the catalog or the
  standard product form).
- BR-10: On a phone or tablet, the catalog product page shows the photo and key
  information above the tabs, with no horizontal scrolling.
- BR-11: Only the catalog product page gets mobile changes. The desktop layout of the
  product page and every other screen stay as they are.

## Information & Outputs

- History entry for Internal Notes: "Internal Notes updated", who, when.
- Downloads: the original file of each document, and the original full-size main photo.

## Exceptions & Edge Cases

- A product with no documents: the Documents tab shows an empty-state message. Product
  managers see a way to add the first document.
- Internal Notes saved with no actual change: no history entry.
- A product without a main photo: no download icon on the photo.
- A non-manager tries to add or remove a document through the Documents tab or the
  standard Documents: refused.
- Files attached in the standard product form's history follow standard Odoo 19 behaviour,
  unchanged by this feature.

## Success Measures

- 100% of Internal Notes changes made after go-live
  appear in the product's standard history with who and when.
- Zero notifications are sent because of Internal Notes change-log entries.
- Any internal user can download any document or main photo in at most 2 taps or clicks
  from the catalog product page.
- On a common phone in portrait (about 375 px wide), the catalog product page needs no
  horizontal scrolling, and all text is readable without zooming.

## Assumptions

- The problem and value are as stated above.
- Comments are out of scope. The change log lives only in the standard product form's
  history, with no history area on the catalog page (Gate 1 revision, recommendation accepted).
- Files attached to comments keep standard behaviour (Gate 1 revision).
- Only product managers manage photos and documents.
- Mobile covers only the catalog product page, on phones and tablets. Editing on a phone
  only needs to work.
- One shared document set, visible to all internal users, with a download for each item.
- The main-photo download is the original size and available to all.
- Document changes are not logged; product-level documents only (Gate 2).

## Open Questions

None.

## Parked Technical Notes

- Standard Odoo: `product.document` (inherits `ir.attachment`) is the "Documents"
  smart button. ACL: `base.group_user` read only, `product.group_product_manager` full CRUD.
- Standard Odoo `product/models/ir_attachment.py` auto-creates a `product.document` (under
  sudo) for every attachment on `product.template`/`product.product` with no `res_field`,
  including chatter attachments. This is kept (BR-3 exception).
- `product.template` already inherits `mail.thread`. The catalog form currently has no
  chatter and gets none. The catalog "Specification" is the standard `description` field,
  labelled "Internal Notes" in the standard product form.
- BR-8: log entries should be internal log notes / tracking (no subtype that notifies
  followers).
