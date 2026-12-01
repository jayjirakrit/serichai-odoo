# Copyright 2026 Dixmit
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
# Copied from OCA ai_tool (commit aaa33af).

from odoo import fields, models
from odoo.tools.mail import html_sanitize, plaintext2html

from ..tools import aitool

try:
    import markdown
except ImportError:
    markdown = None


class AiTool(models.Model):
    _name = "ai.tool"
    _description = "AI Tool"

    name = fields.Char(required=True)
    description = fields.Text()
    model_id = fields.Many2one(
        "ir.model", readonly=True, required=True, ondelete="cascade"
    )
    function_name = fields.Char(readonly=True, required=True)
    kind = fields.Selection(
        [
            ("generic", "Generic"),
            ("generic_model", "Generic but requires a record to work"),
            ("record", "Record"),
        ],
        readonly=True,
        required=True,
        default="record",
    )

    def _get_model_name(self):
        # sudo: ir.model is admin-only; the tool itself runs as the user.
        return self.sudo().model_id.model

    def _get_tool_definition(self):
        func = getattr(self.env[self._get_model_name()], self.function_name)
        return {
            "name": self.name,
            "description": self.description,
            "inputSchema": func._ai_tool["input_schema"],
            "outputSchema": func._ai_tool["output_schema"],
        }

    @aitool(
        input_schema={},
        output_schema={
            "date": {"type": "date"},
        },
    )
    def _ai_get_date(self):
        # User's local date, not the server's UTC date.
        return {"date": fields.Date.context_today(self).isoformat()}

    @aitool(
        input_schema={
            "message": {"type": "string"},
        },
        required_inputs=["message"],
        output_schema={},
    )
    def _ai_post_message(self, message=None, record=None, **kwargs):
        if not record or not record.exists():
            raise ValueError("Record must be provided and exist to post a message")
        record.message_post(body=self._ai_post_message_parse_body(message))
        return {}

    # PROTOTYPE (testing only): needs the `project` addon at call time, not at
    # install time, so the manifest is unchanged. `record` is a project.project.
    @aitool(
        input_schema={
            "limit": {
                "type": "integer",
                "description": "Maximum number of tasks to return (default 100).",
            },
        },
        output_schema={
            "project": {"type": "string"},
            "task_count": {"type": "integer"},
            "tasks": {"type": "array"},
        },
    )
    def _ai_get_project_tasks(self, limit=100, record=None, **kwargs):
        if not record or not record.exists() or record._name != "project.project":
            raise ValueError("A project record is required")
        limit = max(1, min(int(limit or 100), 200))
        # Runs as the current user: record rules apply.
        tasks = self.env["project.task"].search(
            [("project_id", "=", record.id)], limit=limit
        )
        return {
            "project": record.display_name,
            "task_count": len(tasks),
            "tasks": [
                {
                    "name": task.name,
                    "stage": task.stage_id.name or "",
                    "state": task.state,
                    "assignees": task.user_ids.mapped("name"),
                    "deadline": task.date_deadline.isoformat()
                    if task.date_deadline
                    else None,
                    "priority": task.priority,
                }
                for task in tasks
            ],
        }

    def _ai_post_message_parse_body(self, message):
        """Markdown to sanitized HTML; plain text if markdown is missing."""
        if markdown:
            return html_sanitize(markdown.markdown(message))
        return plaintext2html(message)

    def _execute_tool(self, *args, record=None, **kwargs):
        model_name = self._get_model_name()
        if self.kind == "generic":
            return getattr(self.env[model_name], self.function_name)(
                *args, **kwargs
            )
        if not record:
            raise ValueError("Record must be provided for non-generic tools")
        if self.kind == "generic_model":
            return getattr(self.env[model_name], self.function_name)(
                *args, record=record, **kwargs
            )
        elif record._name != model_name:
            raise ValueError(
                f"Record model {record._name} does not match tool "
                f"model {model_name}"
            )
        return getattr(record, self.function_name)(*args, **kwargs) or {}
