# Design: Catalog Menu, New Product Button and Zero-Price Hiding

Spec: `spec.md` · Plan: `plan.md` · Contracts: `contracts/catalog-menu-ui.md` · Tests: `test-design.md`

## 1. Approach

Everything lands in the existing addon `serichai_product_catalog`, in the one view file that already holds the
catalog views, menu and action (`views/product_template_views.xml`). Three independent edits:

- **Menu**: the top-level Catalog entry becomes a plain parent; two children carry the actions. **Products** reuses
  the `product` module's `product.product_template_action` by reference and is shown to all internal users
  (`base.group_user`); the standard ACL keeps deciding what they may do inside it. No new dependency.
- **New**: a native `<header>` button (`type="action"`, `display="always"`, `groups="product.group_product_manager"`)
  in both the kanban and the list, opening a tiny window action that shows the standard product form. Roots keep
  `create="0"`. Non-managers never receive the button node; the create ACL is the real control.
- **Zero price**: `t-if` / `invisible` on `list_price` in the kanban card, the list and the form header only.

No Python in production code, no JavaScript, no SCSS, no ACL, no migration script. Area `frontend` untouched.

## 2. Key decisions

| Decision | Choice | Why / trade-off |
|----------|--------|-----------------|
| Source of "Products" | `product.product_template_action`, no new dependency | The product module's own screen (FR-002), research R1 |
| Who sees Products | `base.group_user` (GATE 2 decision) | Nothing granted (FR-010); side effect: plain users see Cost in the standard list/form (research R8) |
| Clearing parent action | Extra `<record model="ir.ui.menu">` with `action` = False | `<menuitem>` without `action` keeps the old action on `-u` (research R2) |
| New button | Header button with `groups`, same in kanban and list | No JS, works in both views (research R3); one id query per click (`getResIds`) |
| New destination | act_window form, `target=current`, no `view_id` | Standard form, stays after save (FR-005) |
| Hide zero price | Per-node `t-if` / `invisible` | Value still read, no new exposure; Sales tab tile is another node (FR-007) |
| Tests | Business logic only: real access checks and data reads | View wiring/rendering goes to the quickstart walkthrough |

## 3. Flow

```text
Menu:   open Catalog app -> menus filtered by group (internal user) -> [Catalog] [Products]
        Products -> product.product_template_action (standard list; ACL decides read/write)
New:    manager in Catalog (cards or list) -> header button present -> click -> doAction(new-product action)
          -> standard product form (new) -> Save -> stays in form
        non-manager -> button node stripped by the server -> nothing to click;
          forced action call + Save -> ACL AccessError on create (error path, nothing stored)
        double click on New: the second doAction replaces the first form; no record exists until Save
Price:  list_price == 0 -> card/cell/header blank; != 0 -> rendered as today (Sales tab tile unchanged)
```

## 4. Key files

| Requirements | Key files (New / Modified) |
|--------------|----------------------------|
| FR-001..003, FR-010 | `views/product_template_views.xml` (Modified: menus), `__manifest__.py` (Modified: version) |
| FR-004, FR-005 | `views/product_template_views.xml` (Modified: kanban/list header button, new action) |
| FR-006..009 | `views/product_template_views.xml` (Modified: kanban, list, form header) |
| Translation | `i18n/th.po`, `i18n/serichai_product_catalog.pot` (Modified) |
| Tests | `tests/test_catalog_access.py`, `tests/test_catalog_new_product.py` (New); `tests/test_product_catalog.py`, `tests/__init__.py` (Modified) |

### 4.1 backend

#### serichai_product_catalog/views/product_template_views.xml (menus) — Modified — FR-001, FR-002, FR-003, FR-010
**Before** (`views/product_template_views.xml:270-272`)
```xml
    <menuitem id="product_catalog_menu" name="Catalog" sequence="25"
              web_icon="product,static/description/icon.png"
              action="product_catalog_action" groups="base.group_user"/>
```
**After**
```xml
    <menuitem id="product_catalog_menu" name="Catalog" sequence="25"
              web_icon="product,static/description/icon.png"
              groups="base.group_user"/>
    <!-- <menuitem> without action does not clear the action stored by
         an earlier install, so clear it explicitly. -->
    <record id="product_catalog_menu" model="ir.ui.menu">
        <field name="action" eval="False"/>
    </record>

    <menuitem id="product_catalog_menu_catalog" name="Catalog"
              parent="product_catalog_menu" sequence="1"
              action="product_catalog_action" groups="base.group_user"/>

    <!-- The standard Products screen of the product module. Same
         group as the parent: nothing new is granted, the model ACL
         still decides what each user may change. -->
    <menuitem id="product_catalog_menu_products" name="Products"
              parent="product_catalog_menu" sequence="2"
              action="product.product_template_action"
              groups="base.group_user"/>
```
**Change**: parent loses its action (cleared on upgrade too); two children carry the actions; Products reuses the standard action untouched.
**Check**: parent keeps `base.group_user` and its xmlid, so 012 references survive.
**Tests**: TC-001, TC-002, TC-003, TC-004, TC-030

#### serichai_product_catalog/views/product_template_views.xml (New action) — Modified — FR-005
Added next to `product_catalog_action`:
```xml
    <!-- Standard new-product form: no view_id, so the default product.template
         form is used, as in the standard Products screen. Target current:
         after saving, the user stays in the form. -->
    <record id="product_catalog_action_new_product" model="ir.actions.act_window">
        <field name="name">New Product</field>
        <field name="res_model">product.template</field>
        <field name="view_mode">form</field>
        <field name="target">current</field>
    </record>
```
**Check**: no `domain`/`context`, so the defaults are the model defaults (a normal standard product).
**Tests**: TC-010, TC-011, TC-012

#### serichai_product_catalog/views/product_template_views.xml (kanban header button) — Modified — FR-004
**Before** (`views/product_template_views.xml:42-43`)
```xml
            <kanban create="0" delete="0" sample="1" class="o_serichai_product_catalog_kanban">
                <field name="currency_id"/>
```
**After**
```xml
            <kanban create="0" delete="0" sample="1" class="o_serichai_product_catalog_kanban">
                <!-- Native header button, shown to product managers only:
                     the server strips the node for other users. The
                     create ACL stays the real control. -->
                <header>
                    <button name="serichai_product_catalog.product_catalog_action_new_product"
                            type="action" string="New" display="always"
                            class="btn-primary"
                            groups="product.group_product_manager"/>
                </header>
                <field name="currency_id"/>
```
**Change**: managers get New in the cards view; roots keep `create="0"` so no stock New button appears.
**Tests**: TC-011, TC-012 (behaviour); button presence is walkthrough-only

#### serichai_product_catalog/views/product_template_views.xml (list header button) — Modified — FR-004
Differs from the kanban: `<header>` is the first child of `<list>`; same button.
**Before** (`views/product_template_views.xml:79-81`)
```xml
            <list create="0" delete="0" duplicate="0"
                  export_xlsx="0" sample="1" class="o_serichai_product_catalog_list">
                <field name="image_128" widget="image" string=" " options="{'size': [40, 40]}"/>
```
**After**
```xml
            <list create="0" delete="0" duplicate="0"
                  export_xlsx="0" sample="1" class="o_serichai_product_catalog_list">
                <header>
                    <button name="serichai_product_catalog.product_catalog_action_new_product"
                            type="action" string="New" display="always"
                            class="btn-primary"
                            groups="product.group_product_manager"/>
                </header>
                <field name="image_128" widget="image" string=" " options="{'size': [40, 40]}"/>
```
**Change**: same New in the list view (FR-004: both views).
**Tests**: TC-011, TC-012

#### serichai_product_catalog/views/product_template_views.xml (zero price, kanban) — Modified — FR-006, FR-008, FR-009
**Before** (`views/product_template_views.xml:57-61`)
```xml
                        <footer class="px-3 pb-2 pt-1 align-items-center">
                            <field name="list_price" widget="monetary"
                                   options="{'currency_field': 'currency_id'}"
                                   class="o_serichai_product_catalog_price"/>
                            <div class="ms-auto">
```
**After**
```xml
                        <footer class="px-3 pb-2 pt-1 align-items-center">
                            <t t-if="record.list_price.raw_value">
                                <field name="list_price" widget="monetary"
                                       options="{'currency_field': 'currency_id'}"
                                       class="o_serichai_product_catalog_price"/>
                            </t>
                            <div class="ms-auto">
```
**Change**: price only rendered when non-zero; the badge block keeps `ms-auto`, so it stays right-aligned (EC-3).
**Tests**: TC-020 (data unchanged); display is walkthrough-only

#### serichai_product_catalog/views/product_template_views.xml (zero price, list) — Modified — FR-006, FR-009
**Before** (`views/product_template_views.xml:86`)
```xml
                <field name="list_price" widget="monetary" options="{'currency_field': 'currency_id'}"/>
```
**After**
```xml
                <field name="list_price" widget="monetary"
                       options="{'currency_field': 'currency_id'}"
                       invisible="not list_price"/>
```
**Change**: cell is empty for 0; column and row height are kept.
**Tests**: TC-020; display is walkthrough-only

#### serichai_product_catalog/views/product_template_views.xml (zero price, form header) — Modified — FR-006, FR-007
**Before** (`views/product_template_views.xml:128-131`, sidebar only)
```xml
                        <field name="list_price" widget="monetary" readonly="1"
                               options="{'currency_field': 'currency_id'}"
                               class="o_serichai_product_catalog_price o_serichai_product_catalog_price_big"/>
```
**After**
```xml
                        <field name="list_price" widget="monetary" readonly="1"
                               invisible="not list_price"
                               options="{'currency_field': 'currency_id'}"
                               class="o_serichai_product_catalog_price o_serichai_product_catalog_price_big"/>
```
**Change**: only this node; the Sales-tab tile `list_price` and the Purchase tab are not edited.
**Check**: `list_price` is declared twice in the form (modifiers are per node); confirm in the walkthrough that the Sales tile shows "0.00" (Risk 1).
**Tests**: TC-020, TC-021; display is walkthrough-only

#### serichai_product_catalog/__manifest__.py — Modified
**Before** (`__manifest__.py:4`)
```python
    'version': '19.0.1.2.0',
```
**After**
```python
    'version': '19.0.1.3.0',
```
**Change**: version bump so `-u` re-applies view and menu data. `depends` unchanged.
**Tests**: TC-030

#### serichai_product_catalog/i18n/th.po (and .pot) — Modified
```po
#. module: serichai_product_catalog
#: model:ir.ui.menu,name:serichai_product_catalog.product_catalog_menu_products
msgid "Products"
msgstr "สินค้า"

#. module: serichai_product_catalog
#: model:ir.actions.act_window,name:serichai_product_catalog.product_catalog_action_new_product
msgid "New Product"
msgstr "สินค้าใหม่"
```
Also add the `New` button string and the `product_catalog_menu_catalog` reference to the existing "Catalog" entry.
**Tests**: none (walkthrough step 7)

### 4.2 frontend

Not applicable: no file under `static/` changes, no JavaScript, no SCSS.

### 4.3 Tests (shape only; cases in test-design.md)

#### serichai_product_catalog/tests/test_catalog_access.py — New — FR-001, FR-003, FR-010
```python
@tagged('post_install', '-at_install')
class TestCatalogAccess(TransactionCase):

    def test_plain_internal_user_sees_products_entry(self):  # TC-001
        visible = self.env['ir.ui.menu'].with_user(
            self.plain_user)._visible_menu_ids()
        products = self.env.ref(f'{CATALOG}.product_catalog_menu_products')
        self.assertIn(products.id, visible)

    def test_plain_user_cannot_change_products(self):  # TC-003
        Product = self.env['product.template'].with_user(self.plain_user)
        with self.assertRaises(AccessError):
            Product.create({'name': 'Nope'})
```
**Tests**: TC-001..TC-005

#### serichai_product_catalog/tests/test_catalog_new_product.py — New — FR-004, FR-005, FR-007, FR-008
```python
def test_manager_creates_standard_product(self):  # TC-010
    action = self.env.ref(f'{CATALOG}.product_catalog_action_new_product')
    ctx = safe_eval(action.context or '{}')
    product = self.env['product.template'].with_user(
        self.manager_user).with_context(**ctx).create({'name': 'New Std'})
    self.assertTrue(product.active)
    std = self.env.ref('product.product_template_action')
    found = self.env['product.template'].search(
        safe_eval(std.domain or '[]') + [('id', '=', product.id)])
    self.assertEqual(found, product)
```
**Tests**: TC-010..TC-012, TC-020, TC-021

#### serichai_product_catalog/tests/test_product_catalog.py — Modified
**Before** (`tests/test_product_catalog.py:292-296`)
```python
        menu = self.env.ref(f'{CATALOG}.product_catalog_menu')
        self.assertEqual(
            menu.action,
            self.env.ref(f'{CATALOG}.product_catalog_action'))
```
**After**
```python
        child = self.env.ref(f'{CATALOG}.product_catalog_menu_catalog')
        self.assertEqual(
            child.action,
            self.env.ref(f'{CATALOG}.product_catalog_action'))
```
**Change**: the catalog action moved to the child menu; line 82 keeps asserting the parent keeps `base.group_user`. The standard action is now referenced by the Products child on purpose, so the `assertNotEqual(menu.action, std_action)` stays valid for the parent (action cleared).
**Tests**: TC-030, TC-031

## 5. Data & contracts touched

- Contract: [contracts/catalog-menu-ui.md](./contracts/catalog-menu-ui.md) (menu tree, New, zero price).
- Data model: none ([data-model.md](./data-model.md)). ACL used as is: `product.template` create = `product.group_product_manager`.

## 6. Risks, gaps & mismatches

1. **Same field twice in the form**: `list_price` is in the header and the Sales tile; modifiers are per node and 012
   already repeats it, but the walkthrough must confirm the Sales tile still shows "0.00" (US3.AS4).
2. **Cost exposure through Products**: the standard list shows Cost by default (`standard_price`, core group
   `base.group_user`). Plain internal users now see cost in a menu (research R8). Decided at GATE 2; the Catalog itself
   still hides cost.
3. **`-u` leaves the old parent action** unless the explicit `ir.ui.menu` record is present; walkthrough step 2.
4. **Header button side effects**: `MultiRecordViewButton` runs one id search and passes `active_ids` into the new
   form context; the action ignores them. If the catalog grows to very many records the id search grows with it.
5. **Product manager vs ACL**: the button is gated by the group, creation by the ACL; both are `product.group_product_manager`
   today. If core ever splits them, TC-011/012 (real create checks) catch the drift.

## 7. Open questions

None.
