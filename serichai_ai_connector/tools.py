# Copyright 2026 Dixmit
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
# Copied from OCA ai_tool (commit aaa33af).

from odoo.orm.decorators import attrsetter


def aitool(input_schema: dict, output_schema: dict, required_inputs: list = None):
    return attrsetter(
        "_ai_tool",
        {
            "input_schema": {
                "type": "object",
                "properties": input_schema,
                "required": required_inputs or [],
            },
            "output_schema": {
                "type": "object",
                "properties": output_schema,
            },
        },
    )
