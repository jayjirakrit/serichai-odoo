# API Contract: Task Product Line model

Provider: backend, `serichai_project_product` (`project.task.product.line`, ORM/RPC `create`/`write`/`unlink`/
`search_read`). Consumers: the task form (same addon), any RPC client. Data in `data-model.md`.

Conventions: Odoo ORM exceptions (`AccessError`, `ValidationError`, `IntegrityError` surfaced by the web client as a
dialog). No JSON envelope of our own.

## Fields

| Field | Required | Type | Notes |
|-------|----------|------|-------|
| `task_id` | yes | int | FK `project.task`, cascade (Entity) |
| `product_id` | yes | int | goods (`type='consu'`), active at set time (FR-005) |
| `quantity` | no (default 1.0) | float | `>= 0`, decimals allowed (FR-004) |
| `product_uom_id` | n/a | readonly | product's unit, not writable (FR-003) |

## Operations and errors

| Operation | Allowed when | Error id | Error |
|-----------|--------------|----------|-------|
| `search_read` / `read` / `create` / `write` / `unlink` | internal user (`base.group_user`, plain model ACL) | `no_access` | `AccessError` for portal and any user outside `base.group_user`; no record rule, no link to the task's permissions (out of scope) |
| `create` / `write` | `quantity >= 0` | `negative_qty` | `IntegrityError` ("Quantity cannot be negative.") (US1.AS4) |
| `create` / `write` of `product_id` | type `consu` and active | `not_goods` | `ValidationError` naming the product (FR-005) |
| `create` / `write` | any duplicate (`task_id`, `product_id`) | none | accepted (FR-008) |
| `write` of `product_uom_id` | never | `uom_readonly` | ignored (related, readonly) (FR-003) |

Product archived after the line exists: no error, line stays readable (FR-011); `constrains` is not re-run.

## Consumer usage

- **backend** `serichai_project_product/views/project_task_views.xml`: the One2many `product_line_ids` is edited inline
  through the task form; no readonly flag; access is the model ACL only.
- **frontend**: not applicable, no JavaScript.
