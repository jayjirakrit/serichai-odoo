# API Contract Delta: Task form "Product" tab

Extends the core `project.view_task_form2` form (core `project` addon; also inherited by `serichai_project_mo` and
`serichai_project_access`). Only the additions below; the rest of the form is unchanged.

## View inheritance

`serichai_project_product.project_task_view_form` (inherit `project.view_task_form2`):

| Item | Value |
|------|-------|
| Position | new `<page name="product_line_page" string="Product">` after `description_page` |
| Visibility | page has no `invisible`, no `groups`: shown on every task the user can open (spec Assumptions) |
| Field | `product_line_ids`, `nolabel` |
| List | `<list editable="bottom">` with, in order: `product_id`, `quantity`, `product_uom_id` (readonly), button column; no other column (FR-002) |
| `product_id` | `domain="[('type','=','consu')]"`, `options="{'no_create': True, 'no_open': True}"` |
| Button | `type="object" name="action_open_catalog" icon="fa-external-link" title="Open product page"`; clickable for any internal user (FR-010) |
| Task fields added | `product_line_ids` |

Errors: any save error comes from `contracts/task-product-line-api.md` and is shown by the standard dialog.

## Consumer usage

- **backend**: task form users (any internal user who can open the task). Ordering with the existing
  "Manufacturing Orders" tab of `serichai_project_mo` is not specified; both anchor on core pages.
- **frontend**: none.
