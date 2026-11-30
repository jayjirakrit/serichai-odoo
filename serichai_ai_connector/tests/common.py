# Copyright 2026 Serichai
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

import json
from contextlib import contextmanager
from unittest.mock import patch

import requests
from requests.structures import CaseInsensitiveDict

from odoo.tests import TransactionCase, new_test_user


class FakeCall:
    """One HTTP request captured by ``mock_http``."""

    def __init__(self, request, kwargs):
        self.method = request.method
        self.url = request.url
        self.headers = dict(request.headers)
        body = request.body
        if isinstance(body, bytes):
            body = body.decode()
        self.json = json.loads(body) if body else None
        self.timeout = kwargs.get("timeout")
        self.allow_redirects = kwargs.get("allow_redirects", True)


class AiConnectorCase(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.user_admin = new_test_user(
            cls.env, login="ai_admin", groups="base.group_user,base.group_system"
        )
        cls.user_internal = new_test_user(
            cls.env, login="ai_internal", groups="base.group_user"
        )
        cls.user_erp_manager = new_test_user(
            cls.env,
            login="ai_erp_manager",
            groups="base.group_user,base.group_erp_manager",
        )
        Connection = cls.env["ai.connection"]
        cls.connection_openai = Connection.create(
            {
                "name": "DeepSeek test",
                "kind": "openai",
                "url": "https://api.deepseek.com/v1",
                "model": "deepseek-chat",
                "api_key": "sk-test-openai-123",
            }
        )
        cls.connection_anthropic = Connection.create(
            {
                "name": "Claude test",
                "kind": "anthropic",
                "url": "https://api.anthropic.com/v1",
                "model": "claude-sonnet-4-5",
                "api_key": "sk-ant-test-456",
            }
        )
        cls.connection_archived = Connection.create(
            {
                "name": "Archived test",
                "kind": "openai",
                "url": "https://api.openai.com/v1",
                "model": "gpt-4o-mini",
                "active": False,
            }
        )
        cls.partner = cls.env["res.partner"].create({"name": "AI Test"})

    # -- HTTP fake ---------------------------------------------------------
    @contextmanager
    def mock_http(self, *items):
        """Patch ``requests.Session.send``: each call pops the next queued
        ``requests.Response`` (returned) or exception (raised). Yields the
        list of captured ``FakeCall``s; fails on over- or under-consumption.
        """
        queue = list(items)
        calls = []

        def fake_send(session, request, **kwargs):
            calls.append(FakeCall(request, kwargs))
            if not queue:
                raise AssertionError(
                    f"Unexpected HTTP call #{len(calls)} to {request.url}"
                )
            item = queue.pop(0)
            if isinstance(item, BaseException):
                raise item
            item.request = request
            item.url = request.url
            return item

        with patch("requests.Session.send", new=fake_send):
            yield calls
        self.assertFalse(queue, f"{len(queue)} queued HTTP answer(s) not used")

    # -- payload builders --------------------------------------------------
    @staticmethod
    def _response(status, body=None, headers=None):
        response = requests.Response()
        response.status_code = status
        response.headers = CaseInsensitiveDict(headers or {})
        if body is None:
            content = b""
        elif isinstance(body, (dict, list)):
            content = json.dumps(body).encode()
            response.headers.setdefault("Content-Type", "application/json")
        elif isinstance(body, str):
            content = body.encode()
        else:
            content = body
        response._content = content
        response.encoding = "utf-8"
        return response

    def openai_text(self, text, prompt_tokens=10, completion_tokens=5):
        return self._response(
            200,
            {
                "id": "chatcmpl-1",
                "object": "chat.completion",
                "choices": [
                    {
                        "index": 0,
                        "message": {"role": "assistant", "content": text},
                        "finish_reason": "stop",
                    }
                ],
                "usage": {
                    "prompt_tokens": prompt_tokens,
                    "completion_tokens": completion_tokens,
                },
            },
        )

    def openai_tool_calls(self, *calls, prompt_tokens=10, completion_tokens=5):
        """``calls``: ``(name, arguments)`` pairs; dict arguments are JSON
        encoded as the API does, str arguments are sent as-is."""
        tool_calls = [
            {
                "id": f"call_{index}",
                "type": "function",
                "function": {
                    "name": name,
                    "arguments": args if isinstance(args, str) else json.dumps(args),
                },
            }
            for index, (name, args) in enumerate(calls, start=1)
        ]
        return self._response(
            200,
            {
                "id": "chatcmpl-2",
                "object": "chat.completion",
                "choices": [
                    {
                        "index": 0,
                        "message": {
                            "role": "assistant",
                            "content": None,
                            "tool_calls": tool_calls,
                        },
                        "finish_reason": "tool_calls",
                    }
                ],
                "usage": {
                    "prompt_tokens": prompt_tokens,
                    "completion_tokens": completion_tokens,
                },
            },
        )

    def anthropic_text(
        self, *texts, stop_reason="end_turn", input_tokens=10, output_tokens=5,
        thinking=False,
    ):
        content = []
        if thinking:
            content.append({"type": "thinking", "thinking": "", "signature": "sig"})
        content += [{"type": "text", "text": text} for text in texts]
        return self._response(
            200,
            {
                "id": "msg_1",
                "type": "message",
                "role": "assistant",
                "content": content,
                "stop_reason": stop_reason,
                "usage": {"input_tokens": input_tokens, "output_tokens": output_tokens},
            },
        )

    def anthropic_tool_use(self, *calls, thinking=True, input_tokens=10, output_tokens=5):
        """``calls``: ``(name, input)`` pairs."""
        content = []
        if thinking:
            content.append(
                {"type": "thinking", "thinking": "Let me think.", "signature": "sig-abc"}
            )
        content += [
            {"type": "tool_use", "id": f"toolu_{index}", "name": name, "input": args}
            for index, (name, args) in enumerate(calls, start=1)
        ]
        return self._response(
            200,
            {
                "id": "msg_2",
                "type": "message",
                "role": "assistant",
                "content": content,
                "stop_reason": "tool_use",
                "usage": {"input_tokens": input_tokens, "output_tokens": output_tokens},
            },
        )

    def http_error(self, status, body=None, headers=None):
        if body is None:
            body = {"error": {"message": f"HTTP {status}"}}
        return self._response(status, body, headers)
