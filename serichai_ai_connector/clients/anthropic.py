# Copyright 2026 Serichai
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

import json

from .base import AiConnectionClient

ANTHROPIC_VERSION = "2026-10-21"


class AnthropicClient(AiConnectionClient):
    """Claude Messages API."""

    def handle_message(self, messages=None, temperature=None, **kwargs):
        # temperature is never sent: current Claude models reject sampling
        # parameters (R5).
        connection = self._check_settings(require_key=True)
        system, wire = self._wire_messages(messages or [])
        payload = {
            "model": connection.model,
            "max_tokens": connection.max_tokens,
            "messages": wire,
        }
        if system:
            payload["system"] = system
        if self.tools:
            payload["tools"] = [self._wire_tool(tool) for tool in self.tools]
        headers = {
            "x-api-key": connection.api_key,
            "anthropic-version": ANTHROPIC_VERSION,
        }
        data = self._post(self._endpoint("/messages"), headers, payload)
        try:
            return self._parse(data)
        except (KeyError, TypeError, AttributeError, ValueError):
            raise self._unexpected() from None

    def _wire_messages(self, messages):
        system, wire = [], []
        for message in messages:
            role = message["role"]
            if role == "system":
                system.append(message["content"])
            elif role == "tool":
                # All tool results of a round go in one user message.
                block = {
                    "type": "tool_result",
                    "tool_use_id": message["tool_call_id"],
                    "content": message["content"],
                    "is_error": self._is_error(message["content"]),
                }
                if wire and self._is_tool_results(wire[-1]):
                    wire[-1]["content"].append(block)
                else:
                    wire.append({"role": "user", "content": [block]})
            elif role == "assistant":
                # Raw blocks are replayed verbatim: thinking blocks must come
                # back unchanged in a tool loop (R5).
                wire.append(
                    {
                        "role": "assistant",
                        "content": message.get("anthropic_content")
                        or self._blocks(message),
                    }
                )
            else:
                wire.append({"role": "user", "content": message["content"]})
        return "\n\n".join(system), wire

    def _wire_tool(self, tool):
        schema = self._tool_schema(tool)
        return {
            "name": schema["name"],
            "description": schema["description"],
            "input_schema": schema["parameters"],
        }

    def _blocks(self, message):
        """Content blocks for a neutral assistant message (e.g. history from
        another provider)."""
        blocks = []
        if (message.get("content") or "").strip():
            blocks.append({"type": "text", "text": message["content"]})
        blocks += [
            {
                "type": "tool_use",
                "id": call["id"],
                "name": call["name"],
                "input": (
                    call["arguments"] if isinstance(call["arguments"], dict) else {}
                ),
            }
            for call in message.get("tool_calls") or []
        ]
        # Claude refuses empty content and blank text blocks; a placeholder
        # keeps the user/assistant turns alternating (skipping the message
        # would put two user turns side by side).
        return blocks or [{"type": "text", "text": "(no answer)"}]

    @staticmethod
    def _is_tool_results(wire_message):
        content = wire_message["content"]
        return (
            wire_message["role"] == "user"
            and isinstance(content, list)
            and all(block.get("type") == "tool_result" for block in content)
        )

    @staticmethod
    def _is_error(content):
        try:
            result = json.loads(content)
        except (TypeError, ValueError):
            return False
        return isinstance(result, dict) and "error" in result

    def _parse(self, data):
        blocks = data["content"]
        # thinking blocks are not part of the answer
        text = "".join(block["text"] for block in blocks if block["type"] == "text")
        tool_calls = [
            {"id": block["id"], "name": block["name"], "arguments": block["input"]}
            for block in blocks
            if block["type"] == "tool_use"
        ]
        if data.get("stop_reason") == "refusal" and not text:
            text = self._("The AI declined to answer.")  # EC-1: not an error
        usage = data.get("usage") or {}
        # Null token counts count as 0.
        usage = {
            "prompt_tokens": int(usage.get("input_tokens") or 0),
            "completion_tokens": int(usage.get("output_tokens") or 0),
        }
        return {
            "message": {
                "role": "assistant",
                "content": text,
                "tool_calls": tool_calls,
                "anthropic_content": blocks,
            },
            "tool_calls": tool_calls,
            "usage": usage,
        }
