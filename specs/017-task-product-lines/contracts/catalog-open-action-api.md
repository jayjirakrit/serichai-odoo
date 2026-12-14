# API Contract Delta: Open a product's Catalog page

Extends `specs/012-product-catalog` (view `serichai_product_catalog.product_catalog_view_form` on `product.template`,
method `action_open_standard_form`). Nothing in 012 changes; this feature only consumes the view.

## `project.task.product.line.action_open_catalog()` (object method on one record)

Opens the Catalog page of the line's product (FR-009, US2, US3.AS3).

**Request**: record id of the line (button in the task list). No parameters.

**Response 200** (`ir.actions.act_window`)

```json
{"type": "ir.actions.act_window", "res_model": "product.template",
 "res_id": 42, "view_mode": "form",
 "views": [[<product_catalog_view_form id>, "form"]]}
```

Opened by the action service from the task form, so the task stays in the breadcrumb and Back returns to it.

**Error**

| Id | Condition | Error |
|----|-----------|-------|
| `open_no_access` | user cannot read the product template (ACL or rule) | `UserError` "You do not have access to this product's Catalog page." (FR-012, EC-2) |

Archived product: still opens (EC-1). Method is callable by any user who can read the line (any internal user, FR-010).

**Privacy (NFR-001)**: no cost, margin or supplier value is returned or put in context. What the Catalog page then
shows follows 012's group gating (`purchase.group_purchase_user`) unchanged.

## Consumer usage

- **backend** `views/project_task_views.xml`: row button in the Product list.
- **frontend**: none; the web client's action service handles the returned action.
