# Copyright 2026 Serichai
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
# Adapted from OCA ai_tool tests.

from freezegun import freeze_time

from odoo.tests import new_test_user, tagged

from .common import AiConnectorCase


@tagged("post_install", "-at_install")
class TestAiTool(AiConnectorCase):
    # Tool definition and a generic tool
    @freeze_time("2024-01-01")
    def test_tc060_definition_and_generic_tool(self):
        tool = self.env.ref("serichai_ai_connector.current_date")
        definition = tool._get_tool_definition()
        self.assertEqual(definition["name"], "get_date")
        self.assertEqual(definition["inputSchema"]["type"], "object")
        self.assertEqual(definition["outputSchema"]["type"], "object")
        self.assertEqual(tool._execute_tool(), {"date": "2024-01-01"})

    # Post_message posts on the record, with the body sanitised
    def test_tc061_post_message_sanitised(self):
        tool = self.env.ref("serichai_ai_connector.post_message")
        before = self.partner.message_ids
        result = tool._execute_tool(
            message="Hi <script>alert(1)</script>", record=self.partner
        )
        new = self.partner.message_ids - before
        self.assertEqual(result, {})
        self.assertEqual(len(new), 1)
        self.assertIn("Hi", new.body)
        self.assertNotIn("<script>", new.body)

    # A tool that needs a record refuses to run without one
    def test_tc062_missing_record(self):
        tool = self.env.ref("serichai_ai_connector.post_message")
        with self.assertRaises(ValueError):
            tool._execute_tool(message="Hi")

    # A record tool refuses a record of another model
    def test_tc063_wrong_record_model(self):
        tool = self.env.ref("serichai_ai_connector.post_message")
        tool.kind = "record"  # model ai.tool
        with self.assertRaisesRegex(ValueError, "does not match"):
            tool._execute_tool(message="Hi", record=self.partner)

    # The OCA modules defining the same models are excluded
    def test_tc064_oca_modules_excluded(self):
        module = self.env["ir.module.module"].search([("name", "=", "serichai_ai_connector")])
        self.assertEqual(len(module), 1)
        excluded = set(module.exclusion_ids.mapped("name"))
        self.assertLessEqual({"ai_connection", "ai_tool"}, excluded)

    # Get_date returns the user's local date, not the server's
    @freeze_time("2024-01-01 20:00:00")
    def test_get_date_user_timezone(self):
        user = new_test_user(
            self.env, login="ai_bangkok", groups="base.group_user", tz="Asia/Bangkok"
        )
        tool = self.env.ref("serichai_ai_connector.current_date").with_user(user)
        self.assertEqual(tool._execute_tool(), {"date": "2024-01-02"})
