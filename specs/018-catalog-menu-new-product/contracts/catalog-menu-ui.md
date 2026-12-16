# UI Contract: Catalog menu, New button, zero-price display

Provider: `serichai_product_catalog` (area `backend`, XML views). Consumer: Odoo web client (no code of ours, no
JavaScript). Delta on `specs/012-product-catalog` (views `product_catalog_view_*`, action `product_catalog_action`).
Anything not listed is unchanged.

Naming and error conventions: Odoo 19 (menu/view ids per constitution; server errors are Odoo `AccessError`).

## 1. Menu tree

| XML id | Name | Parent | Action | Groups | Seq |
|---|---|---|---|---|---|
| `product_catalog_menu` (kept) | Catalog | root | none (**cleared**) | `base.group_user` | 25 |
| `product_catalog_menu_catalog` (new) | Catalog | `product_catalog_menu` | `product_catalog_action` | `base.group_user` | 1 |
| `product_catalog_menu_products` (new) | Products | `product_catalog_menu` | `product.product_template_action` | `base.group_user` | 2 |

Visibility (FR-001, FR-003, EC-1): every internal user sees Catalog and Products; portal/public see neither.
Inside Products the standard ACL applies unchanged (read for all internal users; create/write/unlink only
`product.group_product_manager`). No group, ACL or rule is added (FR-010).

| Error case id | Condition | Result |
|---|---|---|
| `products_write_refused` | non-manager saves/creates/deletes in the Products screen | standard `AccessError`, nothing stored |

## 2. New button (kanban and list)

Both `<kanban>` and `<list>` roots keep `create="0"` and get a header button:

```xml
<header>
  <button name="serichai_product_catalog.product_catalog_action_new_product" type="action"
          string="New" display="always" class="btn-primary" groups="product.group_product_manager"/>
</header>
```

| User | Button in served arch (both views) | Result |
|---|---|---|
| `product.group_product_manager` | present | **New** in the control panel (FR-004) |
| any other user | removed by the server (`groups`) | no button (US2.AS4, EC-4) |

Action `product_catalog_action_new_product`: `ir.actions.act_window`, `res_model=product.template`,
`view_mode=form`, `target=current`, no `view_id`, no `domain`, no `context` (FR-005; standard form, user stays in it
after saving, US2.AS3). The click also passes `active_ids/active_domain/active_model` of the current list; ignored.

| Error case id | Condition | Result |
|---|---|---|
| `new_no_create_access` | non-manager forces the action call (URL, RPC) and saves | standard `AccessError` on create (ACL), nothing created |

Catalog form: `create="0"` unchanged.

## 3. Zero-price display

| View | Node | Rule | Zero price shows |
|---|---|---|---|
| `product_catalog_view_kanban` | card footer `list_price` | `t-if="record.list_price.raw_value"` | nothing; badges stay right (`ms-auto`) |
| `product_catalog_view_list` | `list_price` column | `invisible="not list_price"` | empty cell, column kept |
| `product_catalog_view_form` | sidebar `list_price` | `invisible="not list_price"` | nothing |
| `product_catalog_view_form` | Sales tab tile `list_price`; Purchase tab | **not modified** (FR-007) | "0.00" as today |

Price > 0 (including negative): rendered as before (FR-008). The value is still sent to the client; only display
changes. Cost, price incl. tax and margin nodes: unchanged (FR-010).

## Consumer usage

- **backend** `views/product_template_views.xml`: the only place that declares all of the above.
- Web client: filters menus by `groups`, renders `header` buttons with `display="always"`, runs the button action as
  a normal `doAction`, evaluates `invisible` per record.
