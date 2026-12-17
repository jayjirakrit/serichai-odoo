# Quickstart: Catalog Documents, Change Log and Mobile Product Page

## 1. Update and test

```bash
cd /home/odoo/serichai-odoo/odoo
../.venv/bin/python3 odoo-bin --addons-path=addons,../muk_web_theme,../serichai-odoo \
  -d serichai-test-012 -u serichai_product_catalog --test-enable --stop-after-init \
  --test-tags /serichai_product_catalog
```

Expect all tests green and no warning about `serichai_product_catalog` in the log. Then run the server
(`./tools/run/run_odoo.sh`, after `-u serichai_product_catalog` on the target DB) and open `?debug=assets`.

Prepare: a product manager, a plain internal user (no product rights), one product with a main photo, two images
and one PDF in its standard Documents, one product without photo or documents, and a follower on the first product.

## 2. Documents tab and photo, any internal user (US1; CR-1, CR-3)

1. Catalog → open the first product → tabs are only **Specification** and **Documents** (no Sales/Purchase, CR-4).
2. **Documents**: a plain list with File name, File Type, Updated (date) and a Download button; rows do not open
   when clicked; no thumbnails, no add, no remove, same for a plain user and a manager (US1.AS1, US1.AS5).
3. Click Download on each row: original file (US1.AS3). A product with no documents: empty list, no message (EC-1).
4. Main photo: the download icon gives the original image named `<product name>.<ext>`; a name with `/` becomes
   `-` (US1.AS4, EC-9). On the second product (no photo): no icon (EC-3).

## 3. Managing documents (standard form only; CR-2)

1. As manager, open the standard product form → Documents: add one file and remove another. Reopen the catalog
   tab: same set (US2.AS3).
2. Optional, on a product with variants: a document attached to one variant is not shown (EC-8).
3. Plain user forcing an add/remove (RPC `product.document.unlink`): access error, documents unchanged (EC-4).

## 4. Change log (US3)

1. Manager edits the Specification in the catalog and saves; then edits Internal Notes in the standard form and
   saves. Standard form chatter: two "Internal Notes updated" entries with author and time, no text (US3.AS1,
   US3.AS3). Save again without change: no new entry (US3.AS2). Clear the notes: one entry (EC-6).
2. Step 3.1 added no change-log entry for documents (EC-7).
3. Follower's inbox and the outgoing mail queue: nothing from these entries (US3.AS4).
4. Catalog product page: no chatter/history area (US3.AS5). Switch the manager to Thai: new labels and the
   entry in Thai (NFR-003).
5. History attachments (observe only, FR-007/EC-5): a file added with the chatter paperclip appears as a
   product document and in the catalog tab; a file sent in a message composer stays a message attachment.
   Both are standard Odoo 19 behaviour, unchanged.

## 5. Phone (portrait, ~375 px; browser device mode or a real phone)

Open a catalog product: photo, name and price above the tabs; no sideways scrolling; text readable;
Documents list and both downloads work (US4.AS1, US4.AS3, SC-004).

## 6. Tablet (~768-1024 px)

Same page fits the width, no sideways scrolling (US4.AS2).

## 7. No regression

Desktop (≥ 1200 px): product page identical to before apart from the new Documents tab, the photo icon and the removed Sales/Purchase tabs; catalog cards,
catalog list and the task Products tab unchanged on desktop and phone (US4.AS4, US4.AS5, FR-013).
