from odoo import fields, models


class ProjectTask(models.Model):
    _inherit = 'project.task'

    product_line_ids = fields.One2many('project.task.product.line', 'task_id', string="Products")
