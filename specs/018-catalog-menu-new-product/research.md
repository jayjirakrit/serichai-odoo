# Research: Catalog Menu, New Product Button and Zero-Price Hiding

All findings come from the vendored Odoo 19.0 source. No NEEDS CLARIFICATION remains.

## R1. Which action is "the original product list", and who sees it?

- **Decision (GATE 2)**: `product.product_template_action` (module `product`, "Products", kanban/list/form, standard
  search, filter "Can be Sold"). Menu `groups="base.group_user"`: every internal user sees **Products**. No new
  dependency: the action and `product.group_product_manager` live in `product`.
- **Why**: it is the product module's own Products screen (FR-002); no copy, no fork (Principle I). Showing it to
  all internal users was decided by the user, replacing the earlier "only users who already open the standard
  screen" rule (spec FR-003, intent BR-2 updated).
- **No new permission**: inside the screen the standard ACL applies. `product.template` is read-only for
  `base.group_user` and create/write/unlink only for `group_product_manager`
  (`product/security/ir.model.access.csv:3,19`); other groups add read only (stock, purchase, mrp, pos).
- **Rejected**: `sale.product_template_action` (needs a `sale` dependency and a salesman group); `stock...` (needs
  `stock`); a copy of the action (drifts from core).

## R2. Menu restructure

- The top-level `product_catalog_menu` currently carries the action. Top-level app menu with children works with
  the same record: no action on the parent, two `<menuitem parent=...>` children. Keep the xmlid so existing
  references (tests, user home action, spec 017) survive.
- On `-u`, `<menuitem>` without `action` does **not** clear an existing action (`odoo/tools/convert.py:303`, only
  sets it when the attribute is present). Add a `<record model="ir.ui.menu">` with `action` = `eval="False"` for the
  parent, otherwise the parent would still open the Catalog and the children would be hidden behind it.
- Visibility: menus are filtered by `group_ids`; both children and the parent use `base.group_user`, so portal and
  public users see none of them.

## R3. Group-gating the New button without JavaScript

- `create` on a view root cannot depend on a group (`groups` on an `xpath` ignores attributes; extension views
  cannot carry groups, `ir_ui_view.py:539`). A node with `groups` **is** removed from the served arch for
  non-members (`_postprocess_access_rights`, `ir_ui_view.py:1359-1368`).
- **Decision (GATE 2)**: a header button, the native pattern of `crm_iap_mine/views/crm_lead_views.xml`:
  `<header><button type="action" name="serichai_product_catalog.product_catalog_action_new_product" string="New"
  display="always" class="btn-primary" groups="product.group_product_manager"/></header>`, in the **list** (`header`
  child of `<list>`, `list_arch_parser.js:157`) and in the **kanban** (`header` child of `<kanban>`,
  `kanban_arch_parser.js:53`). `display="always"` puts it in the control panel without a selection
  (`list_controller.xml:20`, `kanban_controller.xml:16`).
- Visibility behaviour: for a user outside `group_product_manager` the button node is removed by the server in both
  views. It does not depend on the create ACL flag, so both roots keep `create="0"` (no stock "New" button, no
  duplicate). `group_product_manager` is also the only group with the create ACL, so "sees the button" == "may create".
  The ACL remains the real control (Principle III); a forced call by anyone else is refused.
- Side effect: `MultiRecordViewButton.onClick` (`multi_record_view_button.js`) calls `list.getResIds(true)` (one extra
  id search for the current filter) and passes `active_ids/active_domain/active_model` in the context of the opened
  form. The new-product action ignores them. Cost: one id query per click, negligible at catalog size.
- Rejected: auto `create` flag + kanban `on_create` (not available in list); JavaScript patch (out of scope).

## R4. Where does New lead? (FR-005)

- Action `product_catalog_action_new_product`: `ir.actions.act_window`, `res_model=product.template`,
  `view_mode=form`, `target=current`, no `view_id`, so the default (standard) product form is used, the same one the
  standard Products screen opens. After saving the form stays open (standard behaviour, US2.AS3); no code.
- Catalog form keeps `create="0"`.

## R5. Hiding a zero price (FR-006..009)

- Kanban card: `t-if="record.list_price.raw_value"` around the field. The footer already right-aligns the badges
  with `ms-auto`, so the empty left side does not move them (FR-009).
- List: field-level `invisible="not list_price"` renders an empty cell; the column and row height are kept.
- Form header: `invisible="not list_price"` on the sidebar field only; the Sales-tab tile (a separate node) and
  the Purchase tab are not edited (FR-007). A negative price is non-zero and still shows.
- Both are pure view changes: the field value is still sent, so SC-004/FR-010 (no new exposure) hold.

## R6. Upgrade and translation

- Version bump `19.0.1.3.0` so `-u` runs; view records are not `noupdate`, so changes apply on update.
- New translatable strings: menu "Products", button "New", action name "New Product". Add to `th.po` and `.pot`. "Catalog" child reuses the existing entry.

## R7. Existing tests affected

`test_product_catalog.py::test_action_views_load_for_internal_user` and `test_standard_product_views_untouched`
assert `product_catalog_menu.action == product_catalog_action`; both change to the new child menu id.

## R8. What the standard Products screen shows to a plain internal user (exposure note)

- Standard list `product.product_template_tree_view` shows **Cost** (`standard_price`, `optional="show"`) and the
  standard form shows the cost field. The core field has `groups="base.group_user"`, so every internal user can
  already read it over RPC (also noted for 012 in CLAUDE.md). The Catalog hides cost on purpose; **Products does
  not**: after this feature, plain internal users see cost through the menu. Vendor pricelist and margin in the
  standard form follow core groups (purchase user etc.), unchanged.
- FR-010 ("cost display in the Catalog unchanged") still holds; the new exposure is a consequence of the user's
  decision in R1, listed as risk in design.md and checked in the quickstart. Mitigations, if wanted later (not in
  scope): own list view without cost, or group the menu.
- Writes: plain users can open the standard form but saving is refused by the ACL.
