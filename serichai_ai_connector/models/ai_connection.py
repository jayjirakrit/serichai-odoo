# Copyright 2026 Dixmit
# Copyright 2026 Serichai
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
# Copied from OCA ai_connection (commit aaa33af) and adapted.

import json
import logging

import psycopg2

from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError

from ..clients.anthropic import AnthropicClient
from ..clients.openai_compat import OpenAICompatClient

_logger = logging.getLogger(__name__)

DEFAULT_URLS = {
    "openai": "https://api.openai.com/v1",
    "anthropic": "https://api.anthropic.com/v1",
}


class AiConnection(models.Model):
    _name = "ai.connection"
    _description = "AI Connection"
    _max_iterations = 10  # OCA: 50 (FR-009)

    name = fields.Char(required=True)
    # Other addons add a provider with selection_add + _get_client_<kind>.
    kind = fields.Selection(
        [("openai", "OpenAI-compatible"), ("anthropic", "Claude")],
        required=True,
    )
    active = fields.Boolean(default=True)
    url = fields.Char(string="Service Address", groups="base.group_system")
    model = fields.Char(groups="base.group_system")
    temperature = fields.Float(default=0.8)
    # Stored key: never placed in a view; only the clients read it (via sudo).
    api_key = fields.Char(string="Stored Access Key", groups="base.group_system")
    # Write-only entry field: always reads False, so the key never reaches
    # the browser again after it is saved.
    api_key_input = fields.Char(
        string="Access Key",
        compute="_compute_api_key_input",
        inverse="_inverse_api_key_input",
        groups="base.group_system",
    )
    api_key_set = fields.Boolean(
        string="Key saved", compute="_compute_api_key_set", groups="base.group_system"
    )
    timeout = fields.Integer(default=60, help="Seconds to wait for the AI service.")
    max_tokens = fields.Integer(string="Maximum Answer Length", default=16000)

    def _compute_api_key_input(self):
        self.api_key_input = False

    def _inverse_api_key_input(self):
        for connection in self.filtered("api_key_input"):
            connection.api_key = connection.api_key_input
        # Drop the typed value from the cache so a read in the same request
        # (e.g. web_save) returns False, not the key.
        self.invalidate_recordset(["api_key_input"])

    @api.depends("api_key")
    def _compute_api_key_set(self):
        for connection in self:
            connection.api_key_set = bool(connection.api_key)

    @api.constrains("timeout", "max_tokens")
    def _check_limits(self):
        for connection in self:
            if connection.timeout <= 0 or connection.max_tokens <= 0:
                raise ValidationError(
                    self.env._(
                        "The timeout and the maximum answer length must be "
                        "greater than zero."
                    )
                )

    @api.onchange("kind")
    def _onchange_kind(self):
        # A default address follows the kind; a custom one is kept (FR-002).
        if self.kind and (not self.url or self.url in DEFAULT_URLS.values()):
            self.url = DEFAULT_URLS.get(self.kind)

    def action_test_connection(self):
        self.ensure_one()
        self.check_access("write")  # admins only; no HTTP call otherwise (FR-003)
        self._run(prompt="Reply with the word OK.", max_iterations=1)
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "type": "success",
                "message": self.env._(
                    "Connection to %(model)s works.", model=self.sudo().model
                ),
            },
        }

    def action_clear_api_key(self):
        self.ensure_one()
        self.check_access("write")
        self.api_key = False

    def _get_client_openai(self, tools):
        # sudo: url/model/api_key are admin-only fields, but any internal user
        # may *use* a connection (FR-003). The client never returns them.
        return OpenAICompatClient(self.sudo(), tools)

    def _get_client_anthropic(self, tools):
        # sudo: same reason as _get_client_openai.
        return AnthropicClient(self.sudo(), tools)

    def _run(
        self,
        prompt=None,
        tools=None,
        record=None,
        system_prompt=None,
        messages=None,
        max_iterations=None,
        attachments=None,
    ):
        if attachments:
            raise UserError(
                self.env._("This AI connection does not support attachments.")
            )
        messages = list(messages or [])  # never extend the caller's list
        if system_prompt:
            # Before the history: the instructions frame the whole conversation.
            messages.insert(0, {"role": "system", "content": system_prompt})
        if prompt:
            messages.append({"role": "user", "content": prompt})
        return self._run_ai(
            messages, tools=tools, record=record, max_iterations=max_iterations
        )

    def _run_ai(self, messages, tools=None, record=None, max_iterations=None):
        self.ensure_one()
        user = self.env.user
        # Tools and record run as the current user: this drops a caller's
        # sudo(), so tools only do what the user may do (FR-008).
        tools = (tools or self.env["ai.tool"]).with_user(user)
        record = record.with_user(user) if record else record
        client = getattr(self, f"_get_client_{self.kind}")(tools)
        messages = list(messages)
        # A caller may lower the cap (Test connection uses 1), never raise it
        # (NFR-004).
        max_iterations = min(
            max_iterations or self._max_iterations, self._max_iterations
        )
        prompt_tokens = completion_tokens = 0
        for iteration in range(1, max_iterations + 1):
            response = client.handle_message(
                messages=messages, temperature=self.temperature
            )
            messages.append(response["message"])
            usage = response.get("usage") or {}
            # "or 0": a client may report a null count.
            prompt_tokens += usage.get("prompt_tokens") or 0
            completion_tokens += usage.get("completion_tokens") or 0
            if not response.get("tool_calls"):
                return (
                    response["message"]["content"],
                    prompt_tokens,
                    completion_tokens,
                    iteration,
                )
            # Every call gets exactly one reply, in order (FR-007).
            messages.extend(
                self._process_tool_call(tools, tool_call, record)
                for tool_call in response["tool_calls"]
            )
        raise UserError(
            self.env._(
                "The AI request did not finish within %(max)s rounds.",
                max=max_iterations,
            )
        )

    def _process_tool_call(self, tools, tool_call, record):
        """Run one tool call and return its ``tool`` reply message. Never
        raises: unknown tools and failures are answered to the AI."""
        name = tool_call.get("name")
        tool = tools.filtered(lambda t: t.name == name)[:1]
        if not tool:
            return self._process_tool_call_result(
                tool_call,
                {"error": f"Unknown tool {name}", "type": "UnknownTool", "tool": name},
            )
        try:
            # A failing tool leaves no partial change behind (EC-2).
            with self.env.cr.savepoint():
                result = tool._execute_tool(**tool_call["arguments"], record=record)
        except psycopg2.OperationalError:
            # Concurrency errors (serialization failure, lock not available,
            # deadlock) must reach Odoo so it retries the whole request.
            raise
        except Exception as error:  # noqa: BLE001
            # Any failure must be answered, or the provider rejects the next
            # request (FR-007); the savepoint has already rolled back the
            # tool's writes. See plan.md Complexity Tracking.
            _logger.info("AI tool %s failed: %s", name, error)
            result = {"error": str(error), "type": type(error).__name__, "tool": name}
        return self._process_tool_call_result(tool_call, result)

    def _process_tool_call_result(self, tool_call, result):
        return {
            "role": "tool",
            "tool_call_id": tool_call.get("id"),
            "name": tool_call.get("name"),
            "content": json.dumps(result, default=str),
        }
