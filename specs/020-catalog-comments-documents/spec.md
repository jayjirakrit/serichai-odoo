# Feature Specification: Catalog Documents, Change Log and Mobile Product Page

| Feature Branch | Created | Status | Owner |
|---|---|---|---|
| `020-catalog-comments-documents` | 2026-12-17 | Closed; built, Gate 3 approved; amended by CR-1..CR-7 (see Change Requests) | Serichai Group, Product Catalog |

**Input**: User description: "A Documents tab with downloads, a silent change log for Internal Notes, and a phone/tablet layout for the catalog product page" (see the confirmed intent brief in this folder, revised at Gate 1: comments removed from scope; and at Gate 2: document changes are not logged, product-level documents only; and by the change requests after Gate 3 listed at the end of this file, which take precedence over any older wording below).

---

## 💼 Business Context *(mandatory)*

### Current State

Staff look up products in the **Catalog**. The **catalog product page** shows one main photo, key figures and the **Specification** (the same text that the standard product form calls **Internal Notes**). Product managers can edit the Specification and the main photo; every other internal user can only read. Each product also has a set of standard **Documents** (files attached to the product), but they cannot be seen from the catalog. The page also has Sales and Purchase tabs (removed by CR-4). The standard product form keeps a **history** of each product. The catalog product page was designed for a desktop screen.

### Problem / Opportunity

- One photo is not enough to present a product (other angles, details, certificates, PDF brochures), and the photo cannot be downloaded from the catalog.
- Nobody can tell who changed a product's Internal Notes or its documents, or when.
- The catalog product page is hard to use on a phone or tablet, for example while visiting a customer.

### Desired Outcome

From the catalog product page, staff see all documents of a product in a plain list and download any of them, also from a phone or tablet. Changes to the Internal Notes are quietly recorded in the product's standard history, so they can be traced.

---

## 📈 Business Value

### Before / After

| Situation | Before | After |
|---|---|---|
| Showing a product to a customer | One photo, no download | All product-level documents in one read-only list (name, type, updated), each with a download button; main photo downloadable in full size under a readable file name |
| Adding a certificate or brochure | Not possible from the catalog | Product managers add or remove documents in the standard product form (Documents); the catalog tab only lists and downloads (CR-2) |
| "Who changed this spec?" | No answer | The product's standard history shows who updated the Internal Notes, and when |
| Using the catalog on a phone | Desktop layout, sideways scrolling | Photo and key information stacked above the tabs, readable without zooming |

---

## 📐 Scope *(mandatory)*

### In Scope

- A **Documents** tab on the catalog product page: a plain read-only list of the product's standard product-level Documents (File name, Updated, Download); rows are not clickable, only the download button (CR-1).
- ~~Adding and removing documents from that tab, for product managers only.~~ Superseded by CR-2: managers manage documents in the standard product form.
- A download icon on the main product photo (the main photo is not one of the Documents), saved as `<product name>.<ext>` (CR-3).
- The catalog product page keeps only the Specification and Documents tabs; Sales and Purchase tabs, the "Can be Purchased" filter, the Purchase badge and the computed tax-inclusive price, cost and margin are removed (CR-4).
- A silent change log in the product's standard history for Internal Notes updates.
- A phone (portrait) and tablet layout for the catalog product page only.

### Out of Scope

- Comments on the catalog product page, and any history area on the catalog product page. The change log is seen only in the standard product form's history.
- Any change to standard comments, their notifications, or what happens to files attached in the standard product form's history.
- Documents attached to individual product variants: the Documents tab shows product-level documents only.
- Restricted or confidential documents: every internal user sees every document of a product.
- Reordering documents in the catalog.
- Image gallery, thumbnails, larger image view, link icons, empty-state text, a documents kanban or menu (CR-1).
- Adding or removing documents from the catalog page (CR-2).
- Logging changes to other product information (name, reference, price, cost, vendor data, and so on).
- Logging documents added, removed, archived, restored or renamed (deferred; how documents behave is unchanged).
- A special phone layout for editing or uploading (it must work on a phone, but needs no dedicated design).
- Phone or tablet changes to any other screen: catalog cards, catalog list, the task Products tab and all other screens stay as they are.
- Changes to who may edit the Internal Notes or the main photo (unchanged: product managers only).

---

## 👤 User Stories & Acceptance Scenarios *(mandatory)*

### US1: View and download images and documents · 🔴 P1

**As an** internal user, **I want** to see all documents of a product in a list and download any of them, including the main photo, **so that** I can present the product fully and share its files with customers.

**Why P1**: Showing and handing over product material is a core reason staff open the catalog; it works on products that already have documents, with no other story needed.

**Independent test**: As an ordinary internal user, open a product that has two images and one PDF in its standard product-level Documents; check the list, each download and the main-photo download.

| ID | Given | When | Then |
|---|---|---|---|
| US1.AS1 | A product whose standard Documents contain images and other files | Any internal user opens the **Documents** tab | A plain list shows File name, Updated (date) and a Download button per document; rows are not clickable, only the download button (CR-1) |
| ~~US1.AS2~~ | ~~The gallery is shown~~ | ~~The user clicks an image thumbnail~~ | ~~The image opens in a larger view~~ Superseded by CR-1 (no gallery, no thumbnails) |
| US1.AS3 | Any document is shown | The user clicks its download button | The original file is downloaded |
| US1.AS4 | A product with a main photo | Any internal user clicks the download icon on the main photo | The original, full-size photo is downloaded, named `<product name>.<ext>` (CR-3) |
| US1.AS5 | Any internal user, managers included | They view the Documents tab | They see no way to add or remove a document (CR-2) |

---

### US2: Manage documents from the catalog · ~~🟠 P2~~ REMOVED by CR-2

> **Superseded by CR-2.** Managers no longer add or remove documents from the catalog tab; they use the standard product form (Documents). Only the access rule (AS4) still applies, on the standard path. Text below is kept as the original record.

**As a** product manager, **I want** to add and remove documents directly on the catalog product page **so that** I keep product material up to date without leaving the catalog.

**Why P2**: Documents can already be managed from the standard product form, so this saves a detour rather than unlocking something impossible.

**Independent test**: As a product manager, add a file and remove another in the catalog Documents tab; check the product's standard Documents. Then try the same as an ordinary internal user.

| ID | Given | When | Then |
|---|---|---|---|
| ~~US2.AS1~~ | ~~A product manager on the Documents tab~~ | ~~They add a file~~ | ~~The file appears in the tab and in the product's standard Documents~~ Superseded by CR-2 (add in the standard form; core manager right only) |
| ~~US2.AS2~~ | ~~A product manager on the Documents tab~~ | ~~They remove a document~~ | ~~It disappears from the tab and from the standard Documents~~ Superseded by CR-2 |
| US2.AS3 | A document was added or removed in the standard product form | Anyone opens the catalog Documents tab | The tab shows the same set of documents (kept) |
| US2.AS4 | An internal user who is not a product manager | They try to add or remove a document through the standard Documents | The action is refused and the documents are unchanged (kept; the catalog tab offers no such action) |

---

### US3: Traceable changes to Internal Notes · 🟠 P2

**As a** product manager or internal user, **I want** the product's standard history to record who updated the Internal Notes, and when, **so that** I can trust the product information and know whom to ask.

**Why P2**: It builds trust in the information shown, but the catalog is usable without it.

**Independent test**: On a product that has followers, as a product manager, edit the Internal Notes once from the catalog and once from the standard product form; check the history in the standard product form and that no one received a notification.

| ID | Given | When | Then |
|---|---|---|---|
| US3.AS1 | A product manager changes the Internal Notes (Specification in the catalog) | They save | The product's standard history shows "Internal Notes updated", with who and when; the old and new text are not shown |
| US3.AS2 | A product manager saves without changing the Internal Notes | The save completes | No history entry about Internal Notes is added |
| US3.AS3 | The change is made in the catalog instead of the standard product form, or the other way round | The save completes | The same history entry is recorded in the product's standard history |
| US3.AS4 | The product has followers | A change-log entry is recorded | No one is notified because of that entry |
| US3.AS5 | Any internal user opens the catalog product page | They look for the history | The catalog product page shows no history or comment area; the change log is seen in the standard product form |

---

### US4: Read a product on a phone or tablet · 🟡 P3

**As an** internal user away from my desk, **I want** the catalog product page to fit my phone or tablet **so that** I can look up a product and its documents while with a customer.

**Why P3**: Valuable for field visits, but desktop use already covers most work.

**Independent test**: Open a catalog product page on a phone in portrait (about 375 px wide) and on a tablet; read the page, open the Documents tab and download a file. Then check the catalog cards, the catalog list and the desktop product page for any change.

| ID | Given | When | Then |
|---|---|---|---|
| US4.AS1 | A user on a phone in portrait | They open a catalog product page | The photo and key information are stacked above the tabs, with no sideways scrolling and text readable without zooming |
| US4.AS2 | A user on a tablet | They open a catalog product page | The page fits the screen width with no sideways scrolling |
| US4.AS3 | A user on a phone | They view documents and download a file or the main photo | Each action works without zooming or sideways scrolling |
| US4.AS4 | A user on a desktop | They open the catalog product page, cards or list | The layout is the same as before this feature |
| US4.AS5 | A user on a phone | They open catalog cards, the catalog list or any other screen | Those screens are unchanged by this feature |

---

## ⚠️ Edge Cases *(mandatory)*

| ID | Situation | Expected behavior |
|---|---|---|
| EC-1 | A product has no documents | ~~Empty-state message and add button~~ Superseded by CR-1/CR-2: the list is simply empty (no text, no add button) |
| EC-2 | Internal Notes are saved with no actual change | No history entry is added |
| EC-3 | A product has no main photo | No download icon is shown on the photo area |
| EC-4 | A non-manager tries to add or remove a document through the standard Documents (the catalog tab has no such action, CR-2) | The action is refused; documents and history are unchanged |
| EC-5 | A user attaches a file in the standard product form's history | Standard behaviour applies, unchanged by this feature; the catalog Documents tab shows whatever product-level documents exist as a result |
| EC-6 | Internal Notes are cleared completely | Treated as a change: "Internal Notes updated" is recorded |
| EC-7 | A document is added, removed, archived, restored or renamed | No change-log entry is recorded (document changes are not logged in this feature) |
| EC-8 | A document is attached to one variant of the product rather than to the product itself | It is not shown in the catalog Documents tab |
| EC-9 | The product name contains `/`, is blank, or the photo is not a PNG (CR-3) | Photo file name replaces `/` with `-`, uses `image` when the name is blank, and takes the extension from the image bytes (default `png`) |

---

## 📋 Requirements *(mandatory)*

### Functional Requirements

| ID | Requirement | Traces to |
|---|---|---|
| FR-001 | The catalog product page MUST have a **Documents** tab that shows exactly the product's standard product-level Documents (not documents attached to individual variants); a document added or removed in the standard product form MUST show in the tab (BR-1) | US1, US2.AS3, EC-8 |
| FR-002 | Every internal user MUST be able to view and download every document shown in the tab, through the same list for all (BR-2; CR-1) | US1 |
| FR-003 | The Documents tab MUST be a plain read-only list with columns File name, Updated (write date, date) and Download (files only); rows MUST NOT be clickable, only the download button; no gallery, thumbnails, link icon, kanban or menu (BR-4; supersedes the gallery wording, CR-1) | US1 |
| FR-004 | The main product photo MUST have a download icon that delivers the original full-size image to every internal user, saved as `<name>.<ext>` (CR-3); with no main photo, no icon is shown (BR-5) | US1, EC-3, EC-9 |
| ~~FR-005~~ | ~~When a product has no documents, the Documents tab MUST show an empty-state message, with a way to add the first document for product managers only~~ Superseded by CR-1/CR-2: empty list, no message, no add | EC-1 |
| FR-006 | The catalog Documents tab MUST offer no add or remove for anyone; only product managers MUST be able to add or remove documents, in the product's standard Documents; any attempt by another user MUST be refused (BR-3; amended by CR-2) | US1, US2.AS4, EC-4 |
| FR-014 | The catalog product page MUST show only the **Specification** and **Documents** tabs; the Sales and Purchase tabs, the "Can be Purchased" filter, the Purchase badge, `purchase_ok` fields and the computed tax-inclusive price, cost and margin MUST NOT exist; the module no longer needs `purchase` (CR-4) | CR-4 |
| FR-007 | Files attached in the standard product form's history MUST keep their standard behaviour, unchanged by this feature (BR-3) | EC-5 |
| FR-008 | Saving a real change to the Internal Notes, including clearing them, MUST add one history entry "Internal Notes updated" with who and when, without the old or new text; a save with no change MUST add nothing; no change-log entry is added for document changes (BR-6) | US3, EC-2, EC-6, EC-7 |
| FR-009 | Internal Notes change-log entries MUST be recorded whichever screen the change was made from (catalog product page or standard product form) (BR-9) | US3 |
| FR-010 | Change-log entries MUST appear in the product's standard history, seen in the standard product form; the catalog product page MUST NOT show a history or comment area (BR-8) | US3 |
| FR-011 | Internal Notes change-log entries MUST NOT notify anyone, followers included (BR-8) | US3 |
| FR-012 | On a phone (portrait) or tablet, the catalog product page MUST show the photo and key information above the tabs, with no sideways scrolling and text readable without zooming; reading, documents and downloads MUST work there (BR-10) | US4 |
| FR-013 | The desktop layout of the catalog product page, and every other screen on any device (catalog cards, catalog list, task Products tab and the rest), MUST stay as they are (BR-11) | US4 |

### Non-Functional Requirements

| ID | Category | Requirement |
|---|---|---|
| NFR-001 | Traceability | Every Internal Notes change after go-live can be traced to the person who made it and the time |
| NFR-002 | Access | The add/remove restriction on documents is enforced by the system itself (standard Documents ACL), not only by hiding buttons |
| NFR-003 | Language | New labels and history wording are available in Thai and English, like the rest of the catalog |

### Key Entities

| Entity | What it represents | Key information / relationships |
|---|---|---|
| Product | An item shown in the catalog | Name, main photo, Internal Notes (Specification in the catalog); has one standard history and a set of Documents |
| Document | A file attached to a product as a whole (image, PDF, certificate, brochure…) | File name, type, updated date, file content; belongs to one product; managed by product managers in the standard product form |
| Change-log entry | A silent record in the product's standard history | "Internal Notes updated", who, when |

---

## 🎯 Success Criteria *(mandatory)*

| ID | Outcome | Target / how measured |
|---|---|---|
| SC-001 | Changes are traceable | 100% of Internal Notes changes made after go-live appear in the product's standard history with who and when (check a sample made from both the catalog and the standard form) |
| SC-002 | The change log is silent | 0 notifications sent because of Internal Notes change-log entries |
| SC-003 | Downloads are quick to reach | Any internal user downloads any document or the main photo in at most 2 taps or clicks from the catalog product page (one click on the download button, CR-1) |
| SC-004 | The product page works on a phone | On a common phone in portrait (about 375 px wide), the catalog product page needs no sideways scrolling and all text is readable without zooming |
| SC-005 | Document rights hold | 100% of add/remove attempts by non-managers through the standard Documents are refused in testing; the catalog tab offers none (CR-2) |

---

## 🔗 Dependencies *(optional)*

- **Hard (blocks delivery):** The existing catalog product page (spec 012) and the standard product Documents and history features. Module dependencies are now `product` and `project` only (CR-4).
- **Soft (affects completeness):** Product managers upload existing product images, certificates and brochures so the Documents tab is useful from day one.

## 🚨 Risks *(optional)*

| Risk | Probability | Impact | Mitigation |
|---|---|---|---|
| Change-log entries notify followers and create notification noise, leading staff to ignore real messages | Med | Med | FR-011 / SC-002 tested with a product that has followers |
| Staff look for the change log on the catalog product page and do not find it | Med | Low | Product managers are told the change log is in the standard product form's history (FR-010) |
| Documents added or removed are not traceable for now, so a wrongly removed certificate cannot be traced to a person | Low | Med | Deferred by decision; product managers are the only ones who can remove documents, in the standard form (FR-006) |
| The phone layout changes the desktop page or other screens staff rely on | Low | Med | FR-013 checked on desktop and on cards/list after delivery |
| Every internal user sees every document, so a sensitive file uploaded by mistake is visible to all staff | Low | Med | Product managers are told documents are company-wide; restricted documents are out of scope |

---

## 📝 Assumptions *(mandatory)*

- The problem and value are as stated in the confirmed intent brief, revised at Gates 1 and 2.
- Only product managers manage the main photo and documents (documents in the standard product form, CR-2); editing the Internal Notes stays limited to product managers as today.
- There is one shared document set per product, visible to all internal users in the same list, each item downloadable; the Documents tab shows the same product-level set as the product's standard Documents.
- The main-photo download is the original full size and available to all internal users.
- Only Internal Notes updates are logged; document changes and changes to other product information are not logged.
- Changes made before go-live are not reconstructed in the history.
- Phone and tablet support covers only the catalog product page; editing and uploading on a phone only need to work, with no dedicated layout.
- New labels and history wording follow the catalog's existing practice of Thai and English wording (NFR-003).
- "Internal user" means any employee with a regular back-office account; customers and portal users are not concerned.
- CR-4 reverses, for the catalog product page and the catalog search only, parts of earlier specs 012 and 018 (Sales/Purchase tabs, cost and margin, purchase filter and badge).

<details>
<summary>👥 Stakeholders (optional)</summary>

| Role | Name / Team | Interest |
|---|---|---|
| Primary users | All internal staff (sales, production, purchasing) | Find and share product material, also on the road |
| Content owners | Product managers | Keep documents and Internal Notes current, with traceable Internal Notes changes |

</details>

---

## Change Requests (after Gate 3, 2026-12-17)

User-requested changes after the build was approved. They take precedence over older wording above; affected items are marked "Superseded by CR-n" in place.

| ID | Change | Why | Affects |
|---|---|---|---|
| CR-1 | The Documents tab is a plain read-only list of the product-level documents: File name, Updated (write date, date), Download (binary download, files only). Rows are not clickable; only the download button is. No gallery, thumbnails, "No documents yet" text, external-link icon, kanban or menu. Same list for every internal user. | Simpler, safer page: nothing opens by accident, one download action, no per-role copy of the view | US1.AS1-AS3, EC-1, FR-002, FR-003, FR-005 (superseded), SC-003 |
| CR-2 | Managers can no longer add or remove documents from the catalog tab (a single readonly node). They manage documents in the standard product form (standard Documents). The old US2 "manage documents from the catalog" is removed. Core rights are unchanged (managers CRUD, others refused). | One place to manage documents; the catalog stays read-only | US2 (removed; AS3/AS4 kept), US1.AS5, EC-1, EC-4, FR-005, FR-006, NFR-002, SC-005 |
| CR-3 | The main-photo download is a readonly binary download of `image_1920`, saved as `<name>.<ext>`: computed, non-stored `catalog_photo_filename`; `/` replaced by `-`, extension sniffed from the image bytes (default `png`), blank name becomes `image`. | A downloaded photo with a readable, correct file name | US1.AS4, FR-004, EC-9 |
| CR-4 | Sales and Purchase tabs removed from the catalog product page, with the "Can be Purchased" filter, the Purchase badge, `purchase_ok` fields and the computed `catalog_price_incl_tax`, `catalog_cost_incl_tax`, `catalog_margin`. The page has Specification and Documents tabs. Module `depends` is now `['product', 'project']` (`purchase` dropped). Reverses parts of specs 012 and 018 for this page. | The tabs are not used; fewer dependencies and no cost or margin exposure on the page | FR-014, Current State, Dependencies, Assumptions |
| CR-5 | Code and tests simplified, no change to behaviour: the Internal Notes log is written inline in `product.template.write` (no helper methods), entry text "Internal Notes updated", silent. Tests are refactored to business logic only, without TC ids in names (`test_catalog_change_log.py` 10 tests, `test_catalog_documents_access.py` 4 tests; purchase-related tests removed from `test_product_catalog.py`, `test_catalog_access.py`, `test_catalog_new_product.py`, `test_product_line.py`). Review fixes: no link-scheme check (no links in the list), ghost-card CSS removed; the SCSS keeps only the photo download icon rule and the <992 px rules (no Documents SCSS). | Cleaner code, fewer moving parts, tests that describe business rules | FR-008..FR-013 (unchanged behaviour), NFR-001, test-design.md |
| CR-7 | Documents list: the File Type column is removed. Columns are File name, Updated and Download. | `views/product_template_views.xml` list; spec FR-003, US1.AS1, Quickstart §2 |
| CR-6 | Test files merged by model: `test_product_template.py` (product.template: views, search, photo, access, create, change log) and `test_product_document.py` (product.document rights); `test_product_line.py` unchanged. Same 48 tests, 0 failed. | `tests/` only; no behaviour change. |

Result of the gate after the changes: 48 tests, 0 failed; also verified on a fresh database without `purchase`.
