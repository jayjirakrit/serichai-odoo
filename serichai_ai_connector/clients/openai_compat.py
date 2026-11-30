# Copyright 2026 Serichai
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

import json
from urllib.parse import urlparse

from .base import AiConnectionClient

OPENAI_HOST = "api.openai.com"


class OpenAICompatClient(AiConnectionClient):
    """OpenAI Chat Completions API and compatible services (DeepSeek, Qwen,
    self-hosted servers)."""

    def handle_message(self, messages=None, temperature=None, **kwargs):
        connection = self._check_settings(require_key=False)  # EC-6: key optional
        payload = {
            "model": connection.model,
            "messages": [self._wire(message) for message in messages or []],
        }
        if self.tools:
            payload["tools"] = [self._wire_tool(tool) for tool in self.tools]
        if urlparse(connection.url).hostname == OPENAI_HOST:
            # The official API rejects max_tokens and sampling parameters on
            # current models (R6).
            payload["max_completion_tokens"] = connection.max_tokens
        else:
            payload["max_tokens"] = connection.max_tokens
            payload["temperature"] = temperature
        headers = {}
        if connection.api_key:
            headers["Authorization"] = f"Bearer {connection.api_key}"
        data = self._post(self._endpoint("/chat/completions"), headers, payload)
        try:
            answer = data["choices"][0]["message"]
            tool_calls = [
                {
                    "id": call["id"],
                    "name": call["function"]["name"],
                    "arguments": self._parse_arguments(call["function"]["arguments"]),
                }
                for call in answer.get("tool_calls") or []
            ]
            # A refusal comes with null content: it is the answer (EC-1).
            content = answer.get("content") or answer.get("refusal") or ""
            usage = data.get("usage") or {}
            # Null token counts (some compatible services) count as 0.
            usage = {
                "prompt_tokens": int(usage.get("prompt_tokens") or 0),
                "completion_tokens": int(usage.get("completion_tokens") or 0),
            }
        except (KeyError, IndexError, TypeError, AttributeError, ValueError):
            raise self._unexpected() from None
        message = {
            "role": "assistant",
            "content": content,
            "tool_calls": tool_calls,
        }
        return {"message": message, "tool_calls": tool_calls, "usage": usage}

    def _wire(self, message):
        """Neutral history message -> Chat Completions message."""
        role = message["role"]
        if role == "tool":
            return {
                "role": "tool",
                "tool_call_id": message.get("tool_call_id"),
                "content": message.get("content") or "",
            }
        wire = {"role": role, "content": message.get("content") or ""}
        if role == "assistant" and message.get("tool_calls"):
            wire["tool_calls"] = [
                {
                    "id": call["id"],
                    "type": "function",
                    "function": {
                        "name": call["name"],
                        "arguments": self._dump_arguments(call["arguments"]),
                    },
                }
                for call in message["tool_calls"]
            ]
        return wire

    def _wire_tool(self, tool):
        return {"type": "function", "function": self._tool_schema(tool)}

    def _parse_arguments(self, arguments):
        """JSON-decode tool arguments; empty or null arguments mean none
        (``{}``). A non-empty unparsable string is kept raw, so the loop
        answers the call with an error (EC-5)."""
        if not arguments:
            return {}
        try:
            decoded = json.loads(arguments)
        except (TypeError, ValueError):
            return arguments
        return {} if decoded is None else decoded

    def _dump_arguments(self, arguments):
        if isinstance(arguments, str):
            return arguments  # replay unparsable arguments unchanged
        return json.dumps(arguments)
