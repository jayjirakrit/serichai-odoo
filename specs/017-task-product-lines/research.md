# Research: Task Product Lines

Spec: `spec.md` · Plan: `plan.md`. No "NEEDS CLARIFICATION" remains; decisions below.

## R1. Host addon

**Decision**: new addon `serichai_project_product` (`depends`: `project`, `product`, `serichai_product_catalog`).

| Option | Verdict |
|--------|---------|
| Add to `serichai_project_mo` | Rejected. It depends on `mrp`/`project_mrp`/`mail`, is about manufacturing, and FR-013 requires the list to be independent of Finish Goods/MOs. Adding a catalog dependency couples it further. |
| Add to `serichai_product_catalog` | Rejected. Catalog is a product-only addon (no `project` dependency); the line model would invert the direction. |
| New addon | Chosen. One-way chain: new -> catalog (target form view) and new -> `project` (task form). Mirrors `serichai_project_config` / `serichai_project_access` (small addons inheriting `project.task`). |

No dependency on `serichai_project_access` or `serichai_project_security`: restriction is derived from the
task's own access (R3), so the feature works with either role implementation and with plain Odoo groups.

## R2. Click target: how a line opens the Catalog page

Catalog form is on `product.template` (`serichai_product_catalog.product_catalog_view_form`); the line points at
`product.product`. Findings in core `web` (read `x2many_field.js`, `list_arch_parser.js`):

- `<list open_action>` (`list_arch_parser.js:231`) is honoured only by the top-level `ListController`
  (`allowOpenAction`), not inside an x2many.
- In an x2many list, `canOpenRecord = !(archInfo.editable || props.editable)`: an `editable="bottom"` list never opens
  a dialog on row click (click = inline edit for editors, no-op when the field is readonly).
- A row `<button type="object" name="action_open_catalog">` works with no JavaScript, one click, also for readonly
  fields, and saves a new row first.

**Decision**: editable list + trailing icon button (`fa-external-link`) calling
`project.task.product.line.action_open_catalog()`, which returns an `ir.actions.act_window` on `product.template`
with `res_id` and the Catalog form view. Opening through the action service puts the task in the breadcrumb, so
Back/breadcrumb returns to the task (FR-009). No JavaScript, so the **frontend area has no tasks** (constitution:
prefer native views).

**Resolved (user)**: the spec now says the open button on the line (FR-009); a click on the row text edits
only the button opens the page. A JS list renderer patch (precedent: `serichai_project_mo` ships
`many2many_tags_open.js`) could make a cell click open it; not needed (decision: row button).

## R3. ACL only

- **Decision (user, simplified)**: product lines are NOT tied to the task's permissions. Security is the plain model ACL:
  `base.group_user` read/write/create/unlink, portal none. No server guard, no record rule, no `_search` /
  `_check_access` overrides, no UI readonly flag. Tying lines to the task's read/edit rights is explicitly out of scope.
  (This replaces the earlier "Option B" design: write guard on the task plus read rule.)
- No custom group (spec out of scope).

## R4. Data model choices

- `project.task.product.line` (`task_id` cascade, `product_id`, `quantity`, related `product_uom_id`).
- Unit: `related='product.uom_id'`, readonly, not stored (FR-003); follows the product, nothing to keep in sync.
- Quantity: `Float`, `digits='Product Unit'` (core precision, as `product.supplierinfo`), default 1.0, required,
  `models.Constraint('CHECK (quantity >= 0)')` (19.0 style, no `_sql_constraints`). 0 and decimals pass (EC-3, EC-4).
- Goods only (FR-005): field `domain="[('type','=','consu')]"` for the picker (active_test hides archived) **and**
  `@api.constrains('product_id')` for the server (type consu and active). `constrains` fires only when
  `product_id` is written, so a product archived later leaves the line valid and visible (EC-1, FR-011).
- No unique constraint on (task, product) (FR-008). No `sequence`, no price/cost fields (scope).
- `copy`: the One2many keeps Odoo's default (`copy=False`); duplicating a task does not copy lines (decision: not copied).

## R5. Product variants vs template

Lines hold `product.product` (Finish Goods precedent, `type='consu'` domain works on both). The Catalog opens the
`product_tmpl_id`. Variant info is not shown (FR-002 "nothing else"); the product display name carries the variant.

## R6. Catalog access and NFR-001

`action_open_catalog` runs `product_tmpl_id.check_access('read')` as the user; on `AccessError` it raises
`UserError` with a plain message (FR-012). Cost/supplier hiding is already enforced by 012 (computed fields
`groups='purchase.group_purchase_user'`, Purchase page group-gated). The action returns no cost data and puts none
in context; the line model has no cost/supplier field (NFR-001). 012 documents that core still exposes
`standard_price` over RPC to internal users; unchanged and out of scope.

## R7. Tests and gate

`TransactionCase` in the new addon, as `serichai_project_mo/tests`. Access is tested with plain Odoo
users (internal `base.group_user` only, and a portal user), so tests do
not require `serichai_project_access`. Gate: backend gate with `<module>` = `serichai_project_product`; first run
needs `-i` (module not installed in `serichai-test-012`). Frontend gate: not applicable (no `static/`).

## R8. Deploy

New addon, no migration. `serichai-odoo` is already in the addons path; `run_odoo.sh` is unchanged.
Install in `serichai-db` with `-i serichai_project_product`. Thai labels in `i18n/th.po`.
