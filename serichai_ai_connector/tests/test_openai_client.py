# Copyright 2026 Serichai
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

import json
from unittest.mock import patch

from odoo.exceptions import UserError
from odoo.tests import tagged

from .common import AiConnectorCase


@tagged("post_install", "-at_install")
class TestOpenAIClient(AiConnectorCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.tool_date = cls.env.ref("serichai_ai_connector.current_date")

    # TC-030: request shape for an OpenAI-compatible service
    def test_tc030_request_shape(self):
        with self.mock_http(self.openai_text("hello")) as calls:
            self.connection_openai._run("hi", system_prompt="s", tools=self.tool_date)
        self.assertEqual(len(calls), 1)
        call = calls[0]
        self.assertEqual(call.method, "POST")
        self.assertEqual(call.url, "https://api.deepseek.com/v1/chat/completions")
        self.assertEqual(call.headers["Authorization"], "Bearer sk-test-openai-123")
        self.assertEqual(call.timeout, 60)
        body = call.json
        self.assertEqual(body["model"], "deepseek-chat")
        self.assertEqual(
            body["messages"],
            [{"role": "system", "content": "s"}, {"role": "user", "content": "hi"}],
        )
        self.assertEqual(body["max_tokens"], 16000)
        self.assertEqual(body["temperature"], 0.8)
        self.assertEqual(len(body["tools"]), 1)
        tool = body["tools"][0]
        self.assertEqual(tool["type"], "function")
        self.assertEqual(tool["function"]["name"], "get_date")
        self.assertEqual(tool["function"]["description"], "Get the current date.")
        self.assertEqual(tool["function"]["parameters"]["type"], "object")

    # TC-031: tool calls are normalised (arguments decoded, also inside message)
    def test_tc031_response_normalised(self):
        client = self.connection_openai._get_client_openai(self.tool_date)
        with self.mock_http(
            self.openai_tool_calls(
                ("get_date", {"when": "today"}), prompt_tokens=11, completion_tokens=4
            )
        ):
            response = client.handle_message(
                messages=[{"role": "user", "content": "hi"}], temperature=0.8
            )
        expected = [
            {"id": "call_1", "name": "get_date", "arguments": {"when": "today"}}
        ]
        self.assertEqual(response["tool_calls"], expected)
        self.assertEqual(response["message"]["tool_calls"], expected)
        self.assertEqual(response["message"]["role"], "assistant")
        self.assertEqual(
            response["usage"], {"prompt_tokens": 11, "completion_tokens": 4}
        )

    # TC-032: the second request replays the tool call and its reply
    def test_tc032_replay(self):
        with self.mock_http(
            self.openai_tool_calls(("get_date", {})), self.openai_text("ok")
        ) as calls:
            self.connection_openai._run("hi", tools=self.tool_date)
        messages = calls[1].json["messages"]
        self.assertEqual([m["role"] for m in messages], ["user", "assistant", "tool"])
        assistant, tool_reply = messages[1], messages[2]
        self.assertEqual(
            assistant["tool_calls"],
            [
                {
                    "id": "call_1",
                    "type": "function",
                    "function": {"name": "get_date", "arguments": "{}"},
                }
            ],
        )
        self.assertIsInstance(assistant["tool_calls"][0]["function"]["arguments"], str)
        self.assertEqual(tool_reply["tool_call_id"], "call_1")
        self.assertIn("date", json.loads(tool_reply["content"]))

    # TC-033: invalid JSON-Schema types in a tool schema are fixed
    def test_tc033_schema_fix(self):
        schema = {
            "type": "object",
            "properties": {
                "day": {"type": "date"},
                "at": {"type": "datetime"},
                "amount": {"type": "money"},
                "count": {"type": "integer"},
                "days": {"type": "array", "items": {"type": "date"}},
                "nested": {
                    "type": "object",
                    "properties": {
                        "inner": {"type": "date"},
                        "ok": {"type": "boolean"},
                    },
                },
            },
            "required": ["day"],
        }

        def definition(tool):
            return {
                "name": tool.name,
                "description": tool.description,
                "inputSchema": schema,
                "outputSchema": {"type": "object", "properties": {}},
            }

        AiTool = type(self.env["ai.tool"])
        with patch.object(AiTool, "_get_tool_definition", definition), \
                self.mock_http(self.openai_text("ok")) as calls:
            self.connection_openai._run("hi", tools=self.tool_date)
        parameters = calls[0].json["tools"][0]["function"]["parameters"]
        properties = parameters["properties"]
        self.assertEqual(properties["day"], {"type": "string", "format": "date"})
        self.assertEqual(properties["at"], {"type": "string", "format": "date-time"})
        self.assertEqual(properties["amount"], {"type": "string"})
        self.assertEqual(properties["count"], {"type": "integer"})
        self.assertEqual(properties["days"]["type"], "array")
        self.assertEqual(
            properties["days"]["items"], {"type": "string", "format": "date"}
        )
        self.assertEqual(
            properties["nested"]["properties"],
            {"inner": {"type": "string", "format": "date"}, "ok": {"type": "boolean"}},
        )
        self.assertEqual(parameters["type"], "object")
        self.assertEqual(parameters["required"], ["day"])
        # the tool's own schema is not modified
        self.assertEqual(schema["properties"]["day"], {"type": "date"})

    # TC-034: the official OpenAI host gets max_completion_tokens, no temperature
    def test_tc034_official_openai_host(self):
        self.connection_openai.url = "https://api.openai.com/v1"
        with self.mock_http(self.openai_text("hello")) as calls:
            self.connection_openai._run("hi")
        body = calls[0].json
        self.assertEqual(body["max_completion_tokens"], 16000)
        self.assertNotIn("max_tokens", body)
        self.assertNotIn("temperature", body)

    # TC-035: unparsable tool arguments are answered with a TypeError reply
    def test_tc035_bad_tool_arguments(self):
        with self.mock_http(
            self.openai_tool_calls(("get_date", "{not json")), self.openai_text("ok")
        ) as calls:
            answer, *_ = self.connection_openai._run("hi", tools=self.tool_date)
        self.assertEqual(answer, "ok")
        replies = [m for m in calls[1].json["messages"] if m["role"] == "tool"]
        self.assertEqual(len(replies), 1)
        self.assertEqual(json.loads(replies[0]["content"])["type"], "TypeError")
        # the raw arguments are replayed unchanged
        assistant = calls[1].json["messages"][1]
        self.assertEqual(
            assistant["tool_calls"][0]["function"]["arguments"], "{not json"
        )

    # TC-036: attachments are refused before any HTTP call
    def test_tc036_attachments_refused(self):
        attachment = self.env["ir.attachment"].create(
            {"name": "note.txt", "raw": b"hello", "mimetype": "text/plain"}
        )
        with self.mock_http() as calls, \
                self.assertRaisesRegex(UserError, "does not support attachments"):
            self.connection_openai._run("x", attachments=attachment)
        self.assertEqual(len(calls), 0)

    # Review CR5: null token counts are read as 0, never crash the run
    def test_review_cr5_null_usage(self):
        response = self.openai_text("hi")
        body = response.json()
        body["usage"] = {"prompt_tokens": None, "completion_tokens": None}
        with self.mock_http(self._response(200, body)):
            result = self.connection_openai._run("hi")
        self.assertEqual(result, ("hi", 0, 0, 1))

    # Review CR6: empty or null tool arguments mean "no arguments" ({}), so
    # the tool runs; only a non-empty unparsable string stays raw (TC-035)
    def test_review_cr6_empty_tool_arguments(self):
        for raw in ("", "null", None):
            response = self.openai_tool_calls(("get_date", "{}"))
            body = response.json()
            body["choices"][0]["message"]["tool_calls"][0]["function"][
                "arguments"
            ] = raw
            with self.subTest(arguments=raw), self.mock_http(
                self._response(200, body), self.openai_text("ok")
            ) as calls:
                answer, *_ = self.connection_openai._run("hi", tools=self.tool_date)
                self.assertEqual(answer, "ok")
                replies = [m for m in calls[1].json["messages"] if m["role"] == "tool"]
                self.assertIn("date", json.loads(replies[0]["content"]))

    # Review QE1: an OpenAI refusal (refusal text, null content) is the answer
    # (EC-1 / FR-014)
    def test_review_qe1_refusal(self):
        response = self.openai_text(None)
        body = response.json()
        body["choices"][0]["message"]["refusal"] = "I can't help with that."
        with self.mock_http(self._response(200, body)):
            answer, *_ = self.connection_openai._run("x")
        self.assertEqual(answer, "I can't help with that.")
