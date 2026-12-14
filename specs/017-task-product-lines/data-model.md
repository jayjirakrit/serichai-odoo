# Data Model: Task Product Lines

Addon `serichai_project_product`. Spec entities: Task, Product line, Product.

## New model `project.task.product.line`

Table `project_task_product_line`. `_order = 'id'`. No chatter, no tracking, no `active`.

| Field | Type | Rules | Spec |
|-------|------|-------|------|
| `task_id` | Many2one `project.task` | required, `ondelete='cascade'`, indexed | Entity: belongs to one task |
| `product_id` | Many2one `product.product` | required; picker domain `[('type','=','consu')]` (archived hidden by active_test); `@api.constrains` re-checks type `consu` and `active` when set/changed | FR-005, FR-011 |
| `quantity` | Float, `digits='Product Unit'` | required, default `1.0`, `CHECK (quantity >= 0)` | FR-004, EC-3, EC-4 |
| `product_uom_id` | Many2one `uom.uom` | `related='product_id.uom_id'`, readonly, not stored, label "Unit" | FR-003 |

SQL: `CHECK (quantity >= 0)` via `models.Constraint` named `_quantity_non_negative`. No unique index on
(`task_id`, `product_id`) on purpose (FR-008).

## Extended model `project.task`

| Field | Type | Notes |
|-------|------|-------|
| `product_line_ids` | One2many `project.task.product.line` / `task_id` | `copy=False` (default). Separate from `finish_goods_ids` (FR-013) |

## Relationships and lifecycle

```text
project.task 1 ──< project.task.product.line >── 1 product.product ── uom_id ──> uom.uom
```

- Task deleted -> lines deleted (cascade). Product archived -> lines kept and shown (EC-1). Product deleted:
  blocked by the FK as for any referenced product (no `ondelete` override, default `restrict`).
- Lines never create or change `mrp.production` or `finish_goods_ids` (FR-013).

## Access (details in `contracts/task-product-line-api.md`)

| Operation | Rule |
|-----------|------|
| ACL | `base.group_user`: read, write, create, unlink |
| Portal | no ACL |
| Task link | none: lines are not tied to the task's permissions (out of scope) |

No migration: new table only.
