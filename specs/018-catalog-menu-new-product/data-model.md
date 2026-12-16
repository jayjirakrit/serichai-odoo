# Data Model: Catalog Menu, New Product Button and Zero-Price Hiding

No model, field, constraint, index, ACL or record rule is added or changed. No migration.

| Entity | Used as | Change |
|---|---|---|
| `product.template` | Existing; `list_price` (Float/monetary) read by the views | None. `list_price == 0` is the only condition for hiding; no flag stored |
| `ir.ui.menu` | `product_catalog_menu` (parent), 2 new children | Data records only (see contracts/catalog-menu-ui.md) |
| `ir.actions.act_window` | New record for the standard new-product form | Data record only |

Access, unchanged: `product.template` create/write/unlink = `product.group_product_manager`; read = `base.group_user`
(`product/security/ir.model.access.csv`). Core field `standard_price` has `groups="base.group_user"`, so every internal user can read cost on standard screens (research R8).

State: none. Zero price and "no price yet" are the same value (spec Assumptions).
