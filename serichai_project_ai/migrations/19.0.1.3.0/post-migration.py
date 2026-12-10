from odoo import SUPERUSER_ID, api
from odoo.tools import convert_file


def migrate(cr, version):
    """The template is noupdate, so `-u` skips it: import the file again in init mode (same record)."""
    env = api.Environment(cr, SUPERUSER_ID, {})
    convert_file(env, 'serichai_project_ai', 'data/mail_template_data.xml', None,
                 mode='init', noupdate=True)
