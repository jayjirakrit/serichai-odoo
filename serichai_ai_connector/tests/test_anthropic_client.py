# Copyright 2026 Serichai
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

import json

from odoo.tests import tagged

from .common import AiConnectorCase


@tagged("post_install", "-at_install")
class TestAnthropicClient(AiConnectorCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.tool_date = cls.env.ref("serichai_ai_connector.current_date")
        cls.tool_post = cls.env.ref("serichai_ai_connector.post_message")

    # TC-040: request shape for Claude
    def test_tc040_request_shape(self):
        with self.mock_http(self.anthropic_text("hello")) as calls:
            self.connection_anthropic._run(
                "hi", system_prompt="s", tools=self.tool_date
            )
        self.assertEqual(len(calls), 1)
        call = calls[0]
        self.assertEqual(call.url, "https://api.anthropic.com/v1/messages")
        self.assertEqual(call.headers["x-api-key"], "sk-ant-test-456")
        self.assertEqual(call.headers["anthropic-version"], "2026-10-21")
        self.assertEqual(call.timeout, 60)
        body = call.json
        self.assertEqual(body["system"], "s")
        self.assertEqual(body["messages"], [{"role": "user", "content": "hi"}])
        self.assertEqual(body["max_tokens"], 16000)
        self.assertNotIn("temperature", body)
        self.assertEqual(len(body["tools"]), 1)
        tool = body["tools"][0]
        self.assertEqual(tool["name"], "get_date")
        self.assertEqual(tool["description"], "Get the current date.")
        self.assertEqual(tool["input_schema"]["type"], "object")

    # TC-041: text blocks are joined, thinking ignored, usage mapped
    def test_tc041_response_normalised(self):
        with self.mock_http(
            self.anthropic_text(
                "A", "B", thinking=True, input_tokens=5, output_tokens=2
            )
        ):
            answer, prompt_tokens, completion_tokens, rounds = (
                self.connection_anthropic._run("hi")
            )
        self.assertEqual(answer, "AB")
        self.assertEqual((prompt_tokens, completion_tokens), (5, 2))
        self.assertEqual(rounds, 1)

    # TC-042: round-1 blocks (incl. thinking) are replayed verbatim; all tool
    # results go in one user message, the failing one flagged is_error
    def test_tc042_replay_with_thinking(self):
        round_1 = self.anthropic_tool_use(
            ("get_date", {}), ("post_message", {"message": "Hi"}), thinking=True
        )
        round_1_blocks = round_1.json()["content"]
        with self.mock_http(round_1, self.anthropic_text("done")) as calls:
            # no record: post_message fails with ValueError
            answer, *_ = self.connection_anthropic._run(
                "go", tools=self.tool_date | self.tool_post
            )
        self.assertEqual(answer, "done")
        messages = calls[1].json["messages"]
        self.assertEqual([m["role"] for m in messages], ["user", "assistant", "user"])
        self.assertEqual(messages[1]["content"], round_1_blocks)
        self.assertEqual(messages[1]["content"][0]["signature"], "sig-abc")
        results = messages[2]["content"]
        self.assertEqual(len(results), 2)
        self.assertEqual([b["type"] for b in results], ["tool_result", "tool_result"])
        self.assertEqual([b["tool_use_id"] for b in results], ["toolu_1", "toolu_2"])
        self.assertFalse(results[0].get("is_error", False))
        self.assertIn("date", json.loads(results[0]["content"]))
        self.assertIs(results[1]["is_error"], True)
        self.assertEqual(json.loads(results[1]["content"])["type"], "ValueError")

    # TC-043: a refusal is returned as the answer, never raised
    def test_tc043_refusal(self):
        with self.mock_http(
            self.anthropic_text("I can't help", stop_reason="refusal")
        ):
            answer, *_ = self.connection_anthropic._run("x")
        self.assertEqual(answer, "I can't help")
        with self.mock_http(self.anthropic_text(stop_reason="refusal")):
            answer, *_ = self.connection_anthropic._run("x")
        self.assertEqual(answer, "The AI declined to answer.")

    # Review CR5: null token counts are read as 0, never crash the run
    def test_review_cr5_null_usage(self):
        response = self.anthropic_text("hi")
        body = response.json()
        body["usage"] = {"input_tokens": None, "output_tokens": None}
        with self.mock_http(self._response(200, body)):
            result = self.connection_anthropic._run("hi")
        self.assertEqual(result, ("hi", 0, 0, 1))

    # Review CR9: an empty assistant message in the history (no text, no tool
    # calls) is sent as a placeholder text block, never as empty content, so
    # user/assistant turns still alternate
    def test_review_cr9_empty_assistant_history(self):
        history = [
            {"role": "user", "content": "earlier question"},
            {"role": "assistant", "content": "", "tool_calls": []},
        ]
        with self.mock_http(self.anthropic_text("ok")) as calls:
            self.connection_anthropic._run("next", messages=history)
        messages = calls[0].json["messages"]
        self.assertEqual([m["role"] for m in messages], ["user", "assistant", "user"])
        content = messages[1]["content"]
        self.assertIsInstance(content, list)
        self.assertEqual(len(content), 1)
        self.assertEqual(content[0]["type"], "text")
        self.assertTrue(content[0]["text"].strip())
