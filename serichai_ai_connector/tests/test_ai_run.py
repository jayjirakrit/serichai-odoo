# Copyright 2026 Serichai
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

import copy
import json
from unittest.mock import patch

from psycopg2 import errors as pg_errors

from odoo.exceptions import UserError
from odoo.tests import new_test_user, tagged

from .common import AiConnectorCase


@tagged("post_install", "-at_install")
class TestAiRun(AiConnectorCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.tool_date = cls.env.ref("serichai_ai_connector.current_date")
        cls.tool_post = cls.env.ref("serichai_ai_connector.post_message")
        cls.AiTool = type(cls.env["ai.tool"])

    def _patch_post_message(self, replacement):
        """Replace the post_message tool method, keeping its @aitool schema."""
        replacement._ai_tool = self.AiTool._ai_post_message._ai_tool
        return patch.object(self.AiTool, "_ai_post_message", replacement)

    @staticmethod
    def _tool_replies(call):
        return [m for m in call.json["messages"] if m["role"] == "tool"]

    # TC-020: a run without tools returns the answer, summed usage and rounds
    def test_tc020_no_tools(self):
        with self.mock_http(self.openai_text("Hello", 7, 3)) as calls:
            result = self.connection_openai._run("hi", system_prompt="be brief")
        self.assertEqual(result, ("Hello", 7, 3, 1))
        self.assertEqual(len(calls), 1)

    # TC-021: an internal user's tool call posts on the record as that user
    def test_tc021_tool_on_record(self):
        # Posting on a contact needs write access on it (mail post access),
        # i.e. the default "Contact Creation" right of internal users.
        user = new_test_user(
            self.env,
            login="ai_contact_user",
            groups="base.group_user,base.group_partner_manager",
        )
        before = self.partner.message_ids
        with self.mock_http(
            self.openai_tool_calls(("post_message", {"message": "Hi"})),
            self.openai_text("Done"),
        ) as calls:
            answer, _prompt, _completion, rounds = self.connection_openai.with_user(
                user
            )._run("post", tools=self.tool_post, record=self.partner)
        self.assertEqual(answer, "Done")
        self.assertEqual(rounds, 2)
        self.partner.invalidate_recordset(["message_ids"])
        new = self.partner.message_ids - before
        self.assertEqual(len(new), 1)
        self.assertIn("Hi", new.body)
        self.assertEqual(new.author_id, user.partner_id)
        replies = self._tool_replies(calls[1])
        self.assertEqual(len(replies), 1)
        self.assertEqual(replies[0]["tool_call_id"], "call_1")
        self.assertNotIn("error", json.loads(replies[0]["content"]))

    # TC-022: the caller's history list is never modified
    def test_tc022_history_untouched(self):
        history = [
            {"role": "user", "content": "earlier question"},
            {"role": "assistant", "content": "earlier answer"},
        ]
        snapshot = copy.deepcopy(history)
        with self.mock_http(
            self.openai_tool_calls(("get_date", {})), self.openai_text("ok")
        ) as calls:
            answer, *_ = self.connection_openai._run(
                "next", messages=history, tools=self.tool_date
            )
        self.assertEqual(answer, "ok")
        self.assertEqual(len(calls), 2)
        self.assertEqual(history, snapshot)
        self.assertEqual(len(history), 2)

    # TC-023: a call to an unknown tool is answered with an UnknownTool error
    def test_tc023_unknown_tool(self):
        with self.mock_http(
            self.openai_tool_calls(("no_such_tool", {})), self.openai_text("final")
        ) as calls:
            answer, *_ = self.connection_openai._run("go", tools=self.tool_date)
        replies = self._tool_replies(calls[1])
        self.assertEqual(len(replies), 1)
        self.assertEqual(replies[0]["tool_call_id"], "call_1")
        content = json.loads(replies[0]["content"])
        self.assertEqual(content["type"], "UnknownTool")
        self.assertEqual(content["tool"], "no_such_tool")
        self.assertEqual(answer, "final")

    # TC-024: one of two tool calls fails; only its change is undone, both get a reply
    def test_tc024_failing_tool_rolled_back(self):
        def post_then_fail(tool, message=None, record=None, **kwargs):
            record.message_post(body="partial")
            raise ValueError("boom")

        tools = self.tool_date | self.tool_post
        before = len(self.partner.message_ids)
        with self._patch_post_message(post_then_fail), \
                self.mock_http(
                    self.openai_tool_calls(("get_date", {}), ("post_message", {})),
                    self.openai_text("done"),
                ) as calls:
            answer, *_ = self.connection_openai._run(
                "go", tools=tools, record=self.partner
            )
        replies = self._tool_replies(calls[1])
        self.assertEqual([r["tool_call_id"] for r in replies], ["call_1", "call_2"])
        self.assertIn("date", json.loads(replies[0]["content"]))
        failed = json.loads(replies[1]["content"])
        self.assertEqual(failed["type"], "ValueError")
        self.assertIn("boom", failed["error"])
        self.partner.invalidate_recordset(["message_ids"])
        self.assertEqual(len(self.partner.message_ids), before)
        self.assertEqual(answer, "done")

    # TC-025: tools run with the caller's rights even when passed sudo()'ed
    def test_tc025_user_rights_sudo_dropped(self):
        def forbidden_write(tool, message=None, record=None, **kwargs):
            record.write({"name": "X"})
            return {}

        company = self.env.company
        original_name = company.name
        with self._patch_post_message(forbidden_write), \
                self.mock_http(
                    self.openai_tool_calls(("post_message", {"message": "x"})),
                    self.openai_text("done"),
                ) as calls:
            answer, *_ = self.connection_openai.with_user(self.user_internal)._run(
                "go", tools=self.tool_post.sudo(), record=company.sudo()
            )
        company.invalidate_recordset(["name"])
        self.assertEqual(company.name, original_name)
        reply = json.loads(self._tool_replies(calls[1])[0]["content"])
        self.assertEqual(reply["type"], "AccessError")
        self.assertEqual(answer, "done")

    # TC-026: a provider that never stops calling tools is cut off after 10 rounds
    def test_tc026_endless_tool_calls(self):
        answers = [self.openai_tool_calls(("get_date", {})) for _i in range(10)]
        with self.mock_http(*answers) as calls, \
                self.assertRaisesRegex(UserError, "did not finish within 10 rounds"):
            self.connection_openai._run("loop", tools=self.tool_date)
        self.assertEqual(len(calls), 10)

    # Review CR3: the system prompt comes before the caller's history
    def test_review_cr3_system_prompt_first(self):
        history = [
            {"role": "user", "content": "earlier question"},
            {"role": "assistant", "content": "earlier answer"},
        ]
        snapshot = copy.deepcopy(history)
        with self.mock_http(self.openai_text("ok")) as calls:
            self.connection_openai._run("next", system_prompt="s", messages=history)
        self.assertEqual(
            [(m["role"], m["content"]) for m in calls[0].json["messages"]],
            [
                ("system", "s"),
                ("user", "earlier question"),
                ("assistant", "earlier answer"),
                ("user", "next"),
            ],
        )
        self.assertEqual(history, snapshot)

    # Review CR7: a concurrency error in a tool is re-raised (so Odoo retries
    # the request), not answered to the AI as a tool error
    def test_review_cr7_concurrency_error_reraised(self):
        for error_class in (pg_errors.SerializationFailure, pg_errors.LockNotAvailable):
            def conflict(tool, message=None, record=None, error_class=error_class,
                         **kwargs):
                raise error_class("could not serialize access")

            with self.subTest(error=error_class.__name__), \
                    self._patch_post_message(conflict), \
                    self.mock_http(
                        self.openai_tool_calls(("post_message", {"message": "x"}))
                    ) as calls, \
                    self.assertRaises(error_class):
                self.connection_openai._run(
                    "go", tools=self.tool_post, record=self.partner
                )
            self.assertEqual(len(calls), 1)

    # Review QE4: a caller's max_iterations above 10 is clamped to 10
    # (NFR-004); a lower value is kept
    def test_review_qe4_max_iterations_clamped(self):
        answers = [self.openai_tool_calls(("get_date", {})) for _i in range(10)]
        with self.mock_http(*answers) as calls, \
                self.assertRaisesRegex(UserError, "did not finish within 10 rounds"):
            self.connection_openai._run(
                "loop", tools=self.tool_date, max_iterations=20
            )
        self.assertEqual(len(calls), 10)
        with self.mock_http(self.openai_tool_calls(("get_date", {}))) as calls, \
                self.assertRaisesRegex(UserError, "did not finish within 1 rounds"):
            self.connection_openai._run(
                "loop", tools=self.tool_date, max_iterations=1
            )
        self.assertEqual(len(calls), 1)
