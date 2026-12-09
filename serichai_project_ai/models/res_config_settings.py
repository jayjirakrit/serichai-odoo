from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    weekly_summary_connection_id = fields.Many2one(
        'ai.connection', string="Weekly Summary AI Connection",
        config_parameter='serichai_project_weekly_summary.ai_connection_id',
        groups='base.group_system')
