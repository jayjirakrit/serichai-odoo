from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError


class ProjectTaskProductLine(models.Model):
    _name = 'project.task.product.line'
    _description = 'Task Product Line'
    _order = 'id'

    task_id = fields.Many2one('project.task', string="Task", required=True, index=True, ondelete='cascade')
    product_id = fields.Many2one('product.product', string="Product", required=True, domain="[('type', '=', 'consu')]")
    quantity = fields.Float(string="Quantity", digits='Product Unit', default=1.0, required=True)
    product_uom_id = fields.Many2one('uom.uom', string="Unit", related='product_id.uom_id', readonly=True)

    _quantity_non_negative = models.Constraint('CHECK (quantity >= 0)', "Quantity cannot be negative.")

    @api.constrains('product_id')
    def _check_product_is_active_goods(self):
        # Runs when product_id is set or changed only: a product archived later
        for line in self:
            product = line.product_id
            if product.type != 'consu' or not product.active:
                raise ValidationError(self.env._("%(product)s cannot be added: only active goods products are allowed.", product=product.display_name))

    def action_open_catalog(self):
        self.ensure_one()
        template = self.product_id.product_tmpl_id
        if not template.has_access('read'):
            raise UserError(self.env._("You do not have access to this product's Catalog page."))
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'product.template',
            'res_id': template.id,
            'view_mode': 'form',
            'views': [(self.env.ref('serichai_product_catalog.product_catalog_view_form').id, 'form')],
        }
