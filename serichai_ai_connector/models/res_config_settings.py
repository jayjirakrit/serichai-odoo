# Copyright 2026 Serichai
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    # Rows are edited and saved through the connection form dialog.
    ai_connection_ids = fields.Many2many(
        "ai.connection",
        string="AI Connections",
        groups="base.group_system",
        default=lambda self: self.env["ai.connection"].search([]),
    )
