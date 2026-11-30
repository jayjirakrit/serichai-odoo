# Copyright 2026 Dixmit
# Copyright 2026 Serichai
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
# AiConnectionClient copied from OCA ai_connection (commit aaa33af).

import logging
import time

import requests

from odoo.exceptions import UserError

_logger = logging.getLogger(__name__)

# Busy or overloaded provider: retried once.
RETRY_STATUS = {429, 500, 502, 503, 504, 529}

JSON_SCHEMA_TYPES = {
    "string", "number", "integer", "boolean", "object", "array", "null"
}
# Types @aitool allows but providers reject.
SCHEMA_TYPE_FORMATS = {"date": "date", "datetime": "date-time"}


class AiConnectionClient:
    def __init__(self, connection, tools):
        # sudo'ed connection: url/model/api_key are admin-only fields.
        self.connection = connection
        self.tools = tools
        self._ = connection.env._

    def handle_message(self, messages=None, **kwargs):
        """Return ``{"message", "tool_calls", "usage"}``."""
        raise NotImplementedError("Subclasses must implement this method")

    def _check_settings(self, require_key):
        """Raise a UserError naming the first missing setting."""
        connection = self.connection
        missing = None
        if not connection.url:
            missing = self._("address")
        elif not connection.model:
            missing = self._("model")
        elif require_key and not connection.api_key:
            missing = self._("access key")
        if missing:
            raise UserError(
                self._(
                    "AI connection %(name)s has no %(setting)s.",
                    name=connection.name,
                    setting=missing,
                )
            )
        return connection

    def _tool_schema(self, tool):
        """Provider-neutral tool definition with schema types fixed."""
        definition = tool._get_tool_definition()
        return {
            "name": definition["name"],
            "description": definition.get("description") or "",
            "parameters": self._fix_schema(definition["inputSchema"]),
        }

    def _fix_schema(self, schema):
        """Copy of ``schema`` with unknown types turned into ``string``
        (``date``/``datetime`` kept as a ``format``)."""
        if not isinstance(schema, dict):
            return schema
        fixed = dict(schema)
        schema_type = fixed.get("type")
        if isinstance(schema_type, str) and schema_type not in JSON_SCHEMA_TYPES:
            fixed["type"] = "string"
            if schema_type in SCHEMA_TYPE_FORMATS:
                fixed["format"] = SCHEMA_TYPE_FORMATS[schema_type]
        if isinstance(fixed.get("properties"), dict):
            fixed["properties"] = {
                key: self._fix_schema(value)
                for key, value in fixed["properties"].items()
            }
        if "items" in fixed:
            fixed["items"] = self._fix_schema(fixed["items"])
        return fixed

    def _endpoint(self, path):
        return f"{self.connection.url.rstrip('/')}{path}"

    def _unexpected(self):
        return UserError(self._("The AI service returned an unexpected answer."))

    def _post(self, url, headers, payload):
        """POST and return the JSON answer, or raise a plain UserError.
        The key never appears in a message or log line."""
        connection = self.connection
        for attempt in (1, 2):
            try:
                with requests.Session() as session:
                    # No redirects: they would forward the key elsewhere.
                    response = session.post(
                        url,
                        json=payload,
                        headers=headers,
                        timeout=connection.timeout,
                        allow_redirects=False,
                    )
            except requests.Timeout as error:
                _logger.warning(
                    "AI %s: no answer within %ss: %s",
                    connection.name, connection.timeout, self._scrub(str(error)),
                )
                raise UserError(
                    self._(
                        "The AI service did not answer within %(seconds)s seconds.",
                        seconds=connection.timeout,
                    )
                ) from None
            except requests.ConnectionError as error:
                _logger.warning(
                    "AI %s: unreachable: %s", connection.name, self._scrub(str(error))
                )
                raise UserError(
                    self._("The AI service could not be reached.")
                ) from None
            except requests.RequestException as error:
                # Invalid URL, broken answer, ...
                _logger.warning(
                    "AI %s: request failed: %s",
                    connection.name, self._scrub(str(error)),
                )
                raise UserError(
                    self._("The AI service could not be reached.")
                ) from None
            status = response.status_code
            if 300 <= status < 400:
                _logger.warning(
                    "AI %s: redirect (HTTP %s) not followed", connection.name, status
                )
                raise UserError(
                    self._(
                        "The AI service answered with a redirect (HTTP %(status)s). "
                        "Check the service address.",
                        status=status,
                    )
                )
            if status in (401, 403):
                raise UserError(
                    self._(
                        "The AI connection %(name)s is not authorised. "
                        "Contact an administrator.",
                        name=connection.name,
                    )
                )
            if status in RETRY_STATUS:
                _logger.info(
                    "AI %s: busy (HTTP %s), attempt %s",
                    connection.name, status, attempt,
                )
                if attempt == 2:
                    raise UserError(self._("The AI service is busy. Try again later."))
                time.sleep(self._retry_after(response))
                continue
            if status >= 400:
                _logger.warning(
                    "AI %s: HTTP %s %s",
                    connection.name, status, self._scrub(response.text)[:500],
                )
                raise UserError(
                    self._(
                        "The AI service rejected the request: %(detail)s",
                        detail=self._error_detail(response),
                    )
                )
            try:
                return response.json()
            except ValueError:
                raise self._unexpected() from None

    def _retry_after(self, response):
        """``retry-after`` seconds, else 1, capped at the timeout."""
        try:
            seconds = float(response.headers.get("retry-after", 1))
        except ValueError:  # HTTP-date form: not worth parsing
            seconds = 1
        return min(max(seconds, 0), self.connection.timeout)

    def _error_detail(self, response):
        """Provider error text; scrubbed before truncating."""
        try:
            error = response.json().get("error")
        except (ValueError, AttributeError):
            error = None
        if isinstance(error, dict) and error.get("message"):
            return self._scrub(str(error["message"]))[:500]
        return self._scrub(response.text)[:200] or str(response.status_code)

    def _scrub(self, text):
        """Replace the access key with ``***``."""
        key = self.connection.api_key
        if key and text:
            text = text.replace(key, "***")
        return text
