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

## 2. Documents tab and photo, plain user (US1)

1. Catalog → open the first product → **Documents**: images as thumbnails first, the PDF as a row below;
   every item has a download icon; no Add button and no remove icon (US1.AS1, US1.AS5).
2. Click a thumbnail: the full image opens in a new tab (US1.AS2). Download each item: original file (US1.AS3).
3. Main photo: the download icon on the photo gives the original full-size image named after the product
   (US1.AS4). On the second product: no icon (EC-3) and "No documents yet." (EC-1).

## 3. Documents tab, manager (US2)

1. **Add** → upload a file → Save the dialog → Save: the file shows in the tab and under the standard form's
   **Documents** smart button (US2.AS1). Remove a document with its trash icon → Save: gone in both (US2.AS2).
2. Upload a file in the standard Documents screen, reopen the catalog tab: same set (US2.AS3).
3. On the empty product: empty message plus Add (EC-1).
4. Optional, on a product with variants: a document attached to one variant (standard Documents, variant
   filter) is not shown in the catalog tab (EC-8).
5. Plain user forcing an add/remove (RPC `product.document.unlink`): access error, documents unchanged (EC-4).

## 4. Change log (US3)

1. Manager edits the Specification in the catalog and saves; then edits Internal Notes in the standard form and
   saves. Standard form chatter: two "Internal Notes updated" entries with author and time, no text (US3.AS1,
   US3.AS3). Save again without change: no new entry (US3.AS2). Clear the notes: one entry (EC-6).
2. Steps 3.1/3.2 added no change-log entry for documents (EC-7).
3. Follower's inbox and the outgoing mail queue: nothing from these entries (US3.AS4).
4. Catalog product page: no chatter/history area (US3.AS5). Switch the manager to Thai: new labels and the
   entry in Thai (NFR-003).
5. History attachments (observe only, FR-007/EC-5): a file added with the chatter paperclip appears as a
   product document and in the catalog tab; a file sent in a message composer stays a message attachment.
   Both are standard Odoo 19 behaviour, unchanged.

## 5. Phone (portrait, ~375 px; browser device mode or a real phone)

Open a catalog product: photo, name, price and badges above the tabs; no sideways scrolling; text readable;
Documents tab and both downloads work (US4.AS1, US4.AS3, SC-004).

## 6. Tablet (~768-1024 px)

Same page fits the width, no sideways scrolling (US4.AS2).

## 7. No regression

Desktop (≥ 1200 px): product page identical to before apart from the new tab and photo icon; catalog cards,
catalog list and the task Products tab unchanged on desktop and phone (US4.AS4, US4.AS5, FR-013).
