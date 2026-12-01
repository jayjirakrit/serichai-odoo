# Copyright 2026 Serichai
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
# PROTOTYPE (testing only): AI summary of a project's tasks.
#
# Odoo shell example::
#
#     env["project.project"].browse(1).action_ai_summarize_tasks()

from odoo import fields, models
from odoo.exceptions import UserError

SYSTEM_PROMPT = "You are a project assistant. Always answer in English."
SUMMARY_PROMPT = (
    "Use the get_project_tasks tool, then summarize all tasks of this project: "
    "progress by stage, overdue or upcoming deadlines, unassigned tasks and "
    "anything needing attention. Keep it short."
)


class AiSummaryWizard(models.TransientModel):
    _name = "ai.summary.wizard"
    _description = "AI Summary (prototype)"

    title = fields.Char(readonly=True)
    summary = fields.Text(readonly=True)
    usage = fields.Char(readonly=True)


class ProjectProject(models.Model):
    _inherit = "project.project"

    def action_ai_summarize_tasks(self):
        """Ask the AI to summarize this project's tasks; open the result."""
        self.ensure_one()
        connection = self.env["ai.connection"].search([], limit=1)
        if not connection:
            raise UserError(
                self.env._("No AI connection is configured (Settings > General).")
            )
        text, prompt_tokens, completion_tokens, rounds = connection._run(
            prompt=SUMMARY_PROMPT,
            system_prompt=SYSTEM_PROMPT,
            tools=self.env.ref("serichai_ai_connector.project_tasks_tool"),
            record=self,
        )
        wizard = self.env["ai.summary.wizard"].create(
            {
                "title": self.display_name,
                "summary": text,
                "usage": self.env._(
                    "%(model)s - %(p)s prompt / %(c)s answer tokens, %(r)s round(s)",
                    model=connection.sudo().model,
                    p=prompt_tokens,
                    c=completion_tokens,
                    r=rounds,
                ),
            }
        )
        return {
            "type": "ir.actions.act_window",
            "name": self.env._("AI Summary"),
            "res_model": "ai.summary.wizard",
            "res_id": wizard.id,
            "view_mode": "form",
            "target": "new",
        }


class ProjectTask(models.Model):
    _inherit = "project.task"

    def action_ai_summarize_project_tasks(self):
        """Task kanban header button: summarize the open project's tasks.

        A header button gets no records unless some are selected, so the project
        comes from the action context, falling back to the tasks' own project.
        """
        project_id = self.env.context.get("default_project_id")
        project = (
            self.env["project.project"].browse(project_id)
            if isinstance(project_id, int)
            else self.project_id
        )
        if len(project) != 1:
            raise UserError(
                self.env._("Open the tasks of one project to summarize them.")
            )
        return project.action_ai_summarize_tasks()
