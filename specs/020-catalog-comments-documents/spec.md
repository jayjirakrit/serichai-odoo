# Feature Specification: Catalog Documents, Change Log and Mobile Product Page

| Feature Branch | Created | Status | Owner |
|---|---|---|---|
| `020-catalog-comments-documents` | 2026-12-17 | Draft | Serichai Group, Product Catalog |

**Input**: User description: "A Documents tab with downloads, a silent change log for Internal Notes, and a phone/tablet layout for the catalog product page" (see the confirmed intent brief in this folder, revised at Gate 1: comments removed from scope; and at Gate 2: document changes are not logged, product-level documents only).

---

## 💼 Business Context *(mandatory)*

### Current State

Staff look up products in the **Catalog**. The **catalog product page** shows one main photo, key figures and the **Specification** (the same text that the standard product form calls **Internal Notes**). Product managers can edit the Specification and the main photo; every other internal user can only read. Each product also has a set of standard **Documents** (files attached to the product), but they cannot be seen from the catalog. The standard product form keeps a **history** of each product. The catalog product page was designed for a desktop screen.

### Problem / Opportunity

- One photo is not enough to present a product (other angles, details, certificates, PDF brochures), and the photo cannot be downloaded from the catalog.
- Nobody can tell who changed a product's Internal Notes or its documents, or when.
- The catalog product page is hard to use on a phone or tablet, for example while visiting a customer.

### Desired Outcome

From the catalog product page, staff see and download all images and documents of a product, also from a phone or tablet. Changes to the Internal Notes are quietly recorded in the product's standard history, so they can be traced.

---

## 📈 Business Value

### Before / After

| Situation | Before | After |
|---|---|---|
| Showing a product to a customer | One photo, no download | All images and files of the product in one tab, each downloadable; main photo downloadable in full size |
| Adding a certificate or brochure | Not possible from the catalog | Product managers add or remove documents directly on the catalog product page |
| "Who changed this spec?" | No answer | The product's standard history shows who updated the Internal Notes, and when |
| Using the catalog on a phone | Desktop layout, sideways scrolling | Photo and key information stacked above the tabs, readable without zooming |

---

## 📐 Scope *(mandatory)*

### In Scope

- A **Documents** tab on the catalog product page showing the product's standard product-level Documents: images as a gallery, other files as a list, each with a download icon.
- Adding and removing documents from that tab, for product managers only.
- A download icon on the main product photo (the main photo is not one of the Documents).
- A silent change log in the product's standard history for Internal Notes updates.
- A phone (portrait) and tablet layout for the catalog product page only.

### Out of Scope

- Comments on the catalog product page, and any history area on the catalog product page. The change log is seen only in the standard product form's history.
- Any change to standard comments, their notifications, or what happens to files attached in the standard product form's history.
- Documents attached to individual product variants: the Documents tab shows product-level documents only.
- Restricted or confidential documents: every internal user sees every document of a product.
- Reordering documents in the catalog.
- Logging changes to other product information (name, reference, price, cost, vendor data, and so on).
- Logging documents added, removed, archived, restored or renamed (deferred; how documents behave is unchanged).
- A special phone layout for editing or uploading (it must work on a phone, but needs no dedicated design).
- Phone or tablet changes to any other screen: catalog cards, catalog list, the task Products tab and all other screens stay as they are.
- Changes to who may edit the Internal Notes or the main photo (unchanged: product managers only).

---

## 👤 User Stories & Acceptance Scenarios *(mandatory)*

### US1: View and download images and documents · 🔴 P1

**As an** internal user, **I want** to see all images and files of a product and download any of them, including the main photo, **so that** I can present the product fully and share its files with customers.

**Why P1**: Showing and handing over product material is a core reason staff open the catalog; it works on products that already have documents, with no other story needed.

**Independent test**: As an ordinary internal user, open a product that has two images and one PDF in its standard product-level Documents; check the gallery, the list, each download and the main-photo download.

| ID | Given | When | Then |
|---|---|---|---|
| US1.AS1 | A product whose standard Documents contain images and other files | Any internal user opens the **Documents** tab | Images are shown as a gallery of thumbnails and other files as a list, each item with a download icon |
| US1.AS2 | The gallery is shown | The user clicks an image thumbnail | The image opens in a larger view |
| US1.AS3 | Any document is shown | The user clicks its download icon | The original file is downloaded |
| US1.AS4 | A product with a main photo | Any internal user clicks the download icon on the main photo | The original, full-size photo is downloaded |
| US1.AS5 | An ordinary internal user (not a product manager) | They view the Documents tab | They see no way to add or remove a document |

---

### US2: Manage documents from the catalog · 🟠 P2

**As a** product manager, **I want** to add and remove documents directly on the catalog product page **so that** I keep product material up to date without leaving the catalog.

**Why P2**: Documents can already be managed from the standard product form, so this saves a detour rather than unlocking something impossible.

**Independent test**: As a product manager, add a file and remove another in the catalog Documents tab; check the product's standard Documents. Then try the same as an ordinary internal user.

| ID | Given | When | Then |
|---|---|---|---|
| US2.AS1 | A product manager on the Documents tab | They add a file | The file appears in the tab and in the product's standard Documents |
| US2.AS2 | A product manager on the Documents tab | They remove a document | It disappears from the tab and from the product's standard Documents |
| US2.AS3 | A document was added or removed in the standard product form | Anyone opens the catalog Documents tab | The tab shows the same set of documents |
| US2.AS4 | An internal user who is not a product manager | They try to add or remove a document through the Documents tab or the standard Documents | The action is refused and the documents are unchanged |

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
| EC-1 | A product has no documents | The Documents tab shows an empty-state message; product managers also see a way to add the first document |
| EC-2 | Internal Notes are saved with no actual change | No history entry is added |
| EC-3 | A product has no main photo | No download icon is shown on the photo area |
| EC-4 | A non-manager tries to add or remove a document through the catalog Documents tab or the standard Documents | The action is refused; documents and history are unchanged |
| EC-5 | A user attaches a file in the standard product form's history | Standard behaviour applies, unchanged by this feature; the catalog Documents tab shows whatever product-level documents exist as a result |
| EC-6 | Internal Notes are cleared completely | Treated as a change: "Internal Notes updated" is recorded |
| EC-7 | A document is added, removed, archived, restored or renamed | No change-log entry is recorded (document changes are not logged in this feature) |
| EC-8 | A document is attached to one variant of the product rather than to the product itself | It is not shown in the catalog Documents tab |

---

## 📋 Requirements *(mandatory)*

### Functional Requirements

| ID | Requirement | Traces to |
|---|---|---|
| FR-001 | The catalog product page MUST have a **Documents** tab that shows exactly the product's standard product-level Documents (not documents attached to individual variants); a document added or removed in either place MUST be reflected in both (BR-1) | US1, US2, EC-8 |
| FR-002 | Every internal user MUST be able to view and download every document shown in the tab (BR-2) | US1 |
| FR-003 | In the Documents tab, image files MUST be shown as a gallery of thumbnails that open larger when clicked, and other files as a list; every item MUST have a download icon that delivers the original file (BR-4) | US1 |
| FR-004 | The main product photo MUST have a download icon that delivers the original full-size image to every internal user; with no main photo, no icon is shown (BR-5) | US1, EC-3 |
| FR-005 | When a product has no documents, the Documents tab MUST show an empty-state message, with a way to add the first document for product managers only | EC-1 |
| FR-006 | Only product managers MUST be able to add or remove documents through the catalog Documents tab or the product's standard Documents; any such attempt by another user MUST be refused (BR-3) | US1, US2, EC-4 |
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
| NFR-002 | Access | The add/remove restriction on documents is enforced by the system itself, not only by hiding buttons |
| NFR-003 | Language | New labels and history wording are available in Thai and English, like the rest of the catalog |

### Key Entities

| Entity | What it represents | Key information / relationships |
|---|---|---|
| Product | An item shown in the catalog | Name, main photo, Internal Notes (Specification in the catalog); has one standard history and a set of Documents |
| Document | A file attached to a product as a whole (image, PDF, certificate, brochure…) | File name, file content; image or other file; belongs to one product; managed by product managers |
| Change-log entry | A silent record in the product's standard history | "Internal Notes updated", who, when |

---

## 🎯 Success Criteria *(mandatory)*

| ID | Outcome | Target / how measured |
|---|---|---|
| SC-001 | Changes are traceable | 100% of Internal Notes changes made after go-live appear in the product's standard history with who and when (check a sample made from both the catalog and the standard form) |
| SC-002 | The change log is silent | 0 notifications sent because of Internal Notes change-log entries |
| SC-003 | Downloads are quick to reach | Any internal user downloads any document or the main photo in at most 2 taps or clicks from the catalog product page |
| SC-004 | The product page works on a phone | On a common phone in portrait (about 375 px wide), the catalog product page needs no sideways scrolling and all text is readable without zooming |
| SC-005 | Document rights hold | 100% of add/remove attempts by non-managers through the Documents tab or the standard Documents are refused in testing |

---

## 🔗 Dependencies *(optional)*

- **Hard (blocks delivery):** The existing catalog product page (spec 012) and the standard product Documents and history features.
- **Soft (affects completeness):** Product managers upload existing product images, certificates and brochures so the Documents tab is useful from day one.

## 🚨 Risks *(optional)*

| Risk | Probability | Impact | Mitigation |
|---|---|---|---|
| Change-log entries notify followers and create notification noise, leading staff to ignore real messages | Med | Med | FR-011 / SC-002 tested with a product that has followers |
| Staff look for the change log on the catalog product page and do not find it | Med | Low | Product managers are told the change log is in the standard product form's history (FR-010) |
| Documents added or removed are not traceable for now, so a wrongly removed certificate cannot be traced to a person | Low | Med | Deferred by decision; product managers are the only ones who can remove documents (FR-006) |
| The phone layout changes the desktop page or other screens staff rely on | Low | Med | FR-013 checked on desktop and on cards/list after delivery |
| Every internal user sees every document, so a sensitive file uploaded by mistake is visible to all staff | Low | Med | Product managers are told documents are company-wide; restricted documents are out of scope |

---

## 📝 Assumptions *(mandatory)*

- The problem and value are as stated in the confirmed intent brief, revised at Gates 1 and 2.
- Only product managers manage the main photo and documents; editing the Internal Notes stays limited to product managers as today.
- There is one shared document set per product, visible to all internal users, each item downloadable; the Documents tab shows the same product-level set as the product's standard Documents.
- The main-photo download is the original full size and available to all internal users.
- Only Internal Notes updates are logged; document changes and changes to other product information are not logged.
- Changes made before go-live are not reconstructed in the history.
- Phone and tablet support covers only the catalog product page; editing and uploading on a phone only need to work, with no dedicated layout.
- New labels and history wording follow the catalog's existing practice of Thai and English wording (NFR-003).
- "Internal user" means any employee with a regular back-office account; customers and portal users are not concerned.

<details>
<summary>👥 Stakeholders (optional)</summary>

| Role | Name / Team | Interest |
|---|---|---|
| Primary users | All internal staff (sales, production, purchasing) | Find and share product material, also on the road |
| Content owners | Product managers | Keep documents and Internal Notes current, with traceable Internal Notes changes |

</details>
