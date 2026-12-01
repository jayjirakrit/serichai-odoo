# Copyright 2026 Dixmit
# Copyright 2026 Serichai
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
# Copied and adapted from OCA ai_connection / ai_tool (commit aaa33af).

{
    "name": "AI Connector",
    "summary": "Connect Odoo to OpenAI-compatible and Claude AI services",
    "version": "19.0.1.0.0",
    "category": "Technical",
    "license": "AGPL-3",
    "author": "Serichai, Dixmit, Odoo Community Association (OCA)",
    "depends": ["mail", "base_setup", "project"],
    "excludes": ["ai_connection", "ai_tool"],
    "external_dependencies": {"python": ["requests"]},
    "data": [
        "security/ir.model.access.csv",
        "data/ai_tool_data.xml",
        "views/ai_connection_views.xml",
        "views/res_config_settings_views.xml",
        "views/ai_prototype_views.xml",
    ],
    "installable": True,
}
