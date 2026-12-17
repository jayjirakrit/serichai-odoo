import base64

from markupsafe import Markup

from odoo import api, fields, models
from odoo.tools import is_html_empty
from odoo.tools.mimetypes import guess_mimetype

PHOTO_EXTENSIONS = {
    'image/png': 'png', 'image/jpeg': 'jpg', 'image/gif': 'gif',
    'image/webp': 'webp', 'image/svg+xml': 'svg',
}


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    catalog_photo_filename = fields.Char(compute='_compute_catalog_photo_filename')

    @api.depends('name', 'image_1920')
    def _compute_catalog_photo_filename(self):
        for product in self:
            extension = 'png'
            if product.image_1920:
                head = base64.b64decode(product.image_1920[:512] + b'==')
                extension = PHOTO_EXTENSIONS.get(guess_mimetype(head), 'png')
            name = (product.name or '').replace('/', '-').strip() or 'image'
            product.catalog_photo_filename = f'{name}.{extension}'

    def action_open_standard_form(self):
        """Open this product in the regular product form (catalog shortcut)."""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'product.template',
            'res_id': self.id,
            'view_mode': 'form',
            'views': [(self.env.ref(
                'product.product_template_only_form_view').id, 'form')],
        }

    def write(self, vals):
        if 'description' not in vals:
            return super().write(vals)
        notes_before = {product.id: product.description for product in self}
        res = super().write(vals)
        for product in self:
            old, new = notes_before[product.id], product.description
            both_empty = is_html_empty(old) and is_html_empty(new)
            if not both_empty and (old or '') != (new or ''):
                # Silent entry: no old/new text, nobody notified.
                product._message_log(body=Markup('<p>%s</p>') % self.env._("Internal Notes updated"))
        return res
