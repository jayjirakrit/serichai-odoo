# Design: Task Product Lines

Spec: `spec.md` · Plan: `plan.md` · Contracts: `contracts/*.md` · Tests: `test-design.md`

## 1. Approach

A new addon `serichai_project_product` adds one model, `project.task.product.line`, and extends `project.task`
with a One2many and a computed flag. The task form gets a **Product** page (inherit of `project.view_task_form2`)
holding an editable list: product, quantity, unit and one icon button per row.

The button calls `action_open_catalog()`, which returns an act_window on `product.template` with the Catalog form
(feature 012). The action service keeps the task in the breadcrumb, so Back returns to it. Everything is native
views and Python: **the frontend area has no files and no tasks**.

Security: plain model ACL only (`base.group_user` full CRUD, portal none). Lines are NOT tied to the task's permissions (explicitly out of scope, user decision). No guard, no record rule, no overrides. Untouched: `serichai_project_mo` (Finish Goods, MOs),
`serichai_product_catalog`, `serichai_project_access`.

## 2. Key decisions

| Decision | Choice | Why / trade-off |
|----------|--------|-----------------|
| Host | New addon (R1) | `project_mo` is MO-centric (FR-013); catalog must not depend on `project` |
| Click target | Row button + object method, no JS (R2) | Native, one click, works readonly; a row-text click is not an "open" (OQ 1) |
| Security | Model ACL only (R3) | Simplest; not tied to the task's permissions (out of scope) |
| Unit | `related` to `product.uom_id`, not stored | FR-003: cannot differ per line, nothing to sync |
| Goods/active check | picker domain + `@api.constrains('product_id')` | Constraint runs only when `product_id` is written, so later archiving keeps the line (EC-1) |
| Quantity | Float `Product Unit`, `CHECK >= 0`, default 1 | FR-004, EC-3, EC-4 |
| Duplicate task | `product_line_ids` not copied | Spec silent (OQ 2) |

## 3. Flow

```text
Edit:   task form > Product tab > add row > product (consu, active) > qty (default 1) > save
        save -> line.create (model ACL) -> row stored
        qty < 0 -> IntegrityError dialog "Quantity cannot be negative."
Open:   row button -> line.action_open_catalog()
        tmpl.check_access('read') ok -> act_window product.template form (Catalog view, breadcrumb: task > product)
                                  AccessError -> UserError "You do not have access to this product's Catalog page."
Back:   breadcrumb / browser Back -> task form, Product tab data reloaded
Repeat: a second click on the row button re-runs the read-only action; no state changes.
```

## 4. Key files

| Requirements | Key files (New / Modified) |
|--------------|----------------------------|
| FR-001, FR-002, FR-005 | `serichai_project_product/views/project_task_views.xml` (New) |
| FR-002..FR-005, FR-007, FR-008, FR-011 | `serichai_project_product/models/project_task_product_line.py` (New) |
| FR-006 | `security/ir.model.access.csv` (New) |
| FR-009, FR-012, NFR-001 | `action_open_catalog` in the model file (New) |
| FR-001, FR-013 | `serichai_project_product/models/project_task.py` (New) |
| deps, data order | `serichai_project_product/__manifest__.py` (New) |

### 4.1 backend

#### serichai_project_product/__manifest__.py — New
**After**
```python
{
    'name': 'Serichai Project Product Lines',
    'summary': 'Products and quantities covered by a task (contract)',
    'version': '19.0.1.0.0',
    'category': 'Project',
    'depends': ['project', 'product', 'serichai_product_catalog'],
    'data': [
        'security/ir.model.access.csv',
        'security/project_task_product_line_security.xml',
        'views/project_task_views.xml',
    ],
    'installable': True,
    'author': 'Serichai Group',
    'license': 'AGPL-3',
}
```
**Check**: load order security -> views; `serichai_product_catalog` guarantees the Catalog form xmlid exists.
**Tests**: none (module install in the gate)

#### serichai_project_product/models/project_task_product_line.py — New — FR-002..FR-008, FR-010, FR-011
**After**
```python
from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError


class ProjectTaskProductLine(models.Model):
    _name = 'project.task.product.line'
    _description = 'Task Product Line'
    _order = 'id'

    task_id = fields.Many2one(
        'project.task', string="Task", required=True, index=True, ondelete='cascade')
    product_id = fields.Many2one(
        'product.product', string="Product", required=True,
        domain="[('type', '=', 'consu')]")
    quantity = fields.Float(
        string="Quantity", digits='Product Unit', default=1.0, required=True)
    product_uom_id = fields.Many2one(
        'uom.uom', string="Unit", related='product_id.uom_id', readonly=True)

    _quantity_non_negative = models.Constraint(
        'CHECK (quantity >= 0)', "Quantity cannot be negative.")

    @api.constrains('product_id')
    def _check_product_is_active_goods(self):
        # Runs when product_id is set or changed only: a product archived later
        # does not invalidate the line (EC-1, FR-011).
        for line in self:
            product = line.product_id
            if product.type != 'consu' or not product.active:
                raise ValidationError(self.env._(
                    "%(product)s cannot be added: only active goods products are allowed.",
                    product=product.display_name))
```
**Check**: no unique constraint (FR-008); `product_uom_id` is related-readonly so writes to it are ignored (FR-003).
**Tests**: TC-002, TC-003, TC-005, TC-006, TC-007, TC-008, TC-009, TC-010, TC-011, TC-012, TC-016, TC-017

#### serichai_project_product/models/project_task_product_line.py — (same file) open action — FR-009, FR-010, FR-012
**After**
```python
    # ---- Click target ----
    def action_open_catalog(self):
        self.ensure_one()
        template = self.product_id.product_tmpl_id
        if not template.has_access('read'):
            raise UserError(self.env._(
                "You do not have access to this product's Catalog page."))
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'product.template',
            'res_id': template.id,
            'view_mode': 'form',
            'views': [(self.env.ref(
                'serichai_product_catalog.product_catalog_view_form').id, 'form')],
        }
```
**Check**: no `sudo()`. The method returns no cost data (NFR-001).
**Tests**: TC-030, TC-031, TC-032, TC-033, TC-034

#### serichai_project_product/models/project_task.py — New — FR-001, FR-013
**After**
```python
from odoo import fields, models


class ProjectTask(models.Model):
    _inherit = 'project.task'

    product_line_ids = fields.One2many(
        'project.task.product.line', 'task_id', string="Products")
```
**Check**: no reference to `finish_goods_ids` or MOs (FR-013); `copy=False` by default for One2many.
**Tests**: TC-013, TC-014, TC-015

#### serichai_project_product/security/ir.model.access.csv — New — FR-006
**After**
```text
id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink
access_project_task_product_line_user,project.task.product.line.user,model_project_task_product_line,base.group_user,1,1,1,1
```
**Check**: portal gets no ACL; no record rule (lines are not tied to the task's permissions, out of scope).
**Tests**: TC-020, TC-021

#### serichai_project_product/views/project_task_views.xml — New — FR-001, FR-002, FR-005, FR-009
**After**
```xml
<odoo>
    <record id="project_task_view_form_product_line" model="ir.ui.view">
        <field name="name">project.task.form.inherit.product.line</field>
        <field name="model">project.task</field>
        <field name="inherit_id" ref="project.view_task_form2"/>
        <field name="arch" type="xml">
            <xpath expr="//page[@name='description_page']" position="after">
                <page string="Product" name="product_line_page">
                    <field name="product_line_ids" nolabel="1">
                        <list editable="bottom">
                            <field name="product_id"
                                   domain="[('type', '=', 'consu')]"
                                   options="{'no_create': True, 'no_open': True}"/>
                            <field name="quantity"/>
                            <field name="product_uom_id"/>
                            <button name="action_open_catalog" type="object"
                                    icon="fa-external-link"
                                    title="Open product page"/>
                        </list>
                    </field>
                </page>
            </xpath>
        </field>
    </record>
</odoo>
```
**Check**: editable list = no dialog on row click; no `groups`/`invisible` on the page so every task shows it.
**Tests**: TC-040, TC-041, TC-042, TC-043

### 4.2 frontend

Not applicable — no JavaScript, SCSS or QWeb under `static/` (native list + object button). No tasks, no eslint gate; verification is the browser walkthrough in `quickstart.md`.

## 5. Data & contracts touched

- Model and fields: `data-model.md`; model access and errors: `contracts/task-product-line-api.md`.
- Task form page: `contracts/task-product-tab-api.md`; click action: `contracts/catalog-open-action-api.md`.
- Existing: `project.view_task_form2`, `serichai_product_catalog.product_catalog_view_form` (read only).

## 6. Risks, gaps & mismatches

- Spec FR-009 says "clicking a line"; delivered as a row button (R2). Editors clicking the row text edit it.
- The line ACL is full CRUD for `base.group_user` and nothing else restricts it: lines are not tied to the task's permissions (explicitly out of scope, user decision).
- `Product Unit` precision rounds quantity to the configured decimals (default 2): 0.125 is stored as 0.13.
- 012 still exposes `standard_price` over RPC to internal users (documented in CLAUDE.md); unchanged.
- `th.po` must be generated for labels "Product", "Unit", "Open product page", the error messages.

## 7. Open questions

All resolved by the user at GATE 2:

1. Click target: the row button (no JavaScript); FR-009 reworded.
2. Duplicating a task does not copy its product lines.
3. The tab sits right after Description.
