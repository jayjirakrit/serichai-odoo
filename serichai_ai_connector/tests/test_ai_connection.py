# Copyright 2026 Serichai
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from lxml import etree

from odoo import Command
from odoo.exceptions import AccessError, UserError
from odoo.tests import Form, tagged

from .common import AiConnectorCase


@tagged("post_install", "-at_install")
class TestAiConnection(AiConnectorCase):
    def _form_arch(self, user):
        views = self.env["ai.connection"].with_user(user).get_views([(False, "form")])
        return etree.fromstring(views["views"]["form"]["arch"])

    # TC-001: admin creates both kinds; defaults and key flag
    def test_tc001_create_both_kinds(self):
        Connection = self.env["ai.connection"].with_user(self.user_admin)
        for kind, url in (
            ("openai", "https://api.deepseek.com/v1"),
            ("anthropic", "https://api.anthropic.com/v1"),
        ):
            with self.subTest(kind=kind):
                connection = Connection.create(
                    {
                        "name": f"New {kind}",
                        "kind": kind,
                        "url": url,
                        "model": "some-model",
                        "api_key_input": "sk-secret",
                    }
                )
                self.assertEqual(connection.kind, kind)
                self.assertEqual(connection.timeout, 60)
                self.assertEqual(connection.max_tokens, 16000)
                self.assertTrue(connection.api_key_set)
                self.assertEqual(connection.sudo().api_key, "sk-secret")

    # TC-002: choosing the kind prefills an empty address, keeps a typed one
    def test_tc002_address_prefilled(self):
        Connection = self.env["ai.connection"].with_user(self.user_admin)
        for kind, default in (
            ("openai", "https://api.openai.com/v1"),
            ("anthropic", "https://api.anthropic.com/v1"),
        ):
            with self.subTest(kind=kind, url="empty"):
                form = Form(Connection)
                form.kind = kind
                self.assertEqual(form.url, default)
                self.assertFalse(form.model)  # no model prefill
            with self.subTest(kind=kind, url="typed"):
                form = Form(Connection)
                form.url = "http://llm.local/v1"
                form.kind = kind
                self.assertEqual(form.url, "http://llm.local/v1")

    # Review CR1: switching the kind replaces a default address, keeps a custom one
    def test_review_cr1_kind_switch_updates_default_url(self):
        form = Form(self.env["ai.connection"].with_user(self.user_admin))
        form.kind = "openai"
        self.assertEqual(form.url, "https://api.openai.com/v1")
        form.kind = "anthropic"
        self.assertEqual(form.url, "https://api.anthropic.com/v1")
        form.kind = "openai"
        self.assertEqual(form.url, "https://api.openai.com/v1")
        form.url = "http://llm.local/v1"
        form.kind = "anthropic"
        self.assertEqual(form.url, "http://llm.local/v1")

    # TC-003: non-admin cannot read the key or change a connection
    def test_tc003_non_admin_denied(self):
        conn = self.connection_anthropic.with_user(self.user_internal)
        self.assertEqual(conn.name, "Claude test")  # may use it
        self.assertEqual(conn.kind, "anthropic")
        for field in ("api_key", "api_key_input", "url"):
            with self.subTest(field=field), self.assertRaises(AccessError):
                conn.read([field])
        with self.assertRaises(AccessError):
            conn.write({"name": "Changed"})
        with self.assertRaises(AccessError):
            self.env["ai.connection"].with_user(self.user_internal).create(
                {"name": "x", "kind": "openai"}
            )

    # TC-004: form arch per role
    def test_tc004_arch_per_role(self):
        user_arch = self._form_arch(self.user_internal)
        admin_arch = self._form_arch(self.user_admin)
        for name in ("api_key_input", "url", "model"):
            with self.subTest(field=name):
                self.assertFalse(user_arch.xpath(f"//field[@name='{name}']"))
                self.assertTrue(admin_arch.xpath(f"//field[@name='{name}']"))
        button = "//button[@name='action_test_connection']"
        self.assertFalse(user_arch.xpath(button))
        self.assertTrue(admin_arch.xpath(button))
        # the stored key is never in any view
        self.assertFalse(admin_arch.xpath("//field[@name='api_key']"))

    # TC-005: settings block for admins, default = active connections
    def test_tc005_settings_block_admin(self):
        Settings = self.env["res.config.settings"].with_user(self.user_admin)
        arch = etree.fromstring(
            Settings.get_views([(False, "form")])["views"]["form"]["arch"]
        )
        self.assertTrue(arch.xpath("//block[@id='ai_connector']"))
        self.assertTrue(arch.xpath("//field[@name='ai_connection_ids']"))
        default_ids = Settings.default_get(["ai_connection_ids"])["ai_connection_ids"]
        # default_get returns ids or [Command.set(ids)] depending on the field
        if default_ids and isinstance(default_ids[0], (list, tuple)):
            default_ids = default_ids[0][2]
        self.assertIn(self.connection_openai.id, default_ids)
        self.assertIn(self.connection_anthropic.id, default_ids)
        self.assertNotIn(self.connection_archived.id, default_ids)
        self.assertEqual(
            set(default_ids), set(self.env["ai.connection"].search([]).ids)
        )

    # TC-006: settings field hidden for a settings user without group_system
    def test_tc006_settings_hidden_for_non_admin(self):
        fields = self.env["res.config.settings"].with_user(self.user_erp_manager).fields_get()
        self.assertNotIn("ai_connection_ids", fields)
        admin_fields = self.env["res.config.settings"].with_user(self.user_admin).fields_get()
        self.assertIn("ai_connection_ids", admin_fields)

    # TC-007: the key is write-only
    def test_tc007_key_write_only(self):
        self.connection_openai.api_key = "sk-old"
        conn = self.connection_openai.with_user(self.user_admin)
        conn.write({"api_key_input": "sk-new"})
        self.assertEqual(conn.sudo().api_key, "sk-new")
        # read in the same cache, as web_save does after writing
        self.assertFalse(conn.read(["api_key_input"])[0]["api_key_input"])
        conn.write({"api_key_input": False})
        self.assertEqual(conn.sudo().api_key, "sk-new")
        self.assertTrue(conn.api_key_set)

    # TC-008: saving settings neither deletes nor duplicates connections
    def test_tc008_settings_save_keeps_connections(self):
        Connection = self.env["ai.connection"].with_context(active_test=False)
        before = Connection.search([])
        settings = self.env["res.config.settings"].with_user(self.user_admin).create(
            {
                "ai_connection_ids": [
                    Command.set([self.connection_openai.id, self.connection_anthropic.id])
                ]
            }
        )
        settings.execute()
        self.assertEqual(Connection.search([]), before)

    # TC-009: test connection succeeds
    def test_tc009_test_connection_ok(self):
        conn = self.connection_anthropic.with_user(self.user_admin)
        with self.mock_http(self.anthropic_text("OK")) as calls:
            action = conn.action_test_connection()
        self.assertEqual(action["type"], "ir.actions.client")
        self.assertEqual(action["tag"], "display_notification")
        self.assertEqual(action["params"]["type"], "success")
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0].json["max_tokens"], 16000)

    # TC-010: test connection with a refused key
    def test_tc010_test_connection_wrong_key(self):
        conn = self.connection_anthropic.with_user(self.user_admin)
        with self.mock_http(self.http_error(401)) as calls, \
                self.assertRaises(UserError) as error:
            conn.action_test_connection()
        message = str(error.exception)
        self.assertIn("not authorised", message)
        self.assertNotIn("sk-ant-test-456", message)
        self.assertEqual(len(calls), 1)

    # TC-011: a non-admin cannot test a connection, no HTTP call
    def test_tc011_non_admin_cannot_test(self):
        conn = self.connection_anthropic.with_user(self.user_internal)
        with self.mock_http() as calls, self.assertRaises(AccessError):
            conn.action_test_connection()
        self.assertEqual(len(calls), 0)

    # TC-012: a missing setting is named, no HTTP call
    def test_tc012_missing_setting(self):
        Connection = self.env["ai.connection"]
        cases = (
            ("address", {"kind": "openai", "model": "m", "url": False}),
            ("model", {"kind": "openai", "url": "http://llm.local/v1", "model": False}),
            ("access key", {"kind": "anthropic", "url": "https://api.anthropic.com/v1",
                            "model": "m"}),
        )
        for setting, values in cases:
            with self.subTest(setting=setting):
                conn = Connection.create({"name": f"Missing {setting}", **values})
                with self.mock_http() as calls, self.assertRaises(UserError) as error:
                    conn.with_user(self.user_internal)._run("hi")
                self.assertIn(setting, str(error.exception))
                self.assertEqual(len(calls), 0)

    # TC-013: self-hosted OpenAI-compatible service without key
    def test_tc013_self_hosted_without_key(self):
        conn = self.env["ai.connection"].create(
            {
                "name": "Local LLM",
                "kind": "openai",
                "url": "http://llm.local/v1",
                "model": "qwen",
            }
        )
        with self.mock_http(self.openai_text("Hello")) as calls:
            answer, *_ = conn.with_user(self.user_internal)._run("hi")
        self.assertEqual(answer, "Hello")
        self.assertEqual(calls[0].url, "http://llm.local/v1/chat/completions")
        self.assertNotIn("authorization", {k.lower() for k in calls[0].headers})

    # TC-014: remove the key; non-admins cannot
    def test_tc014_clear_api_key(self):
        conn = self.connection_openai.with_user(self.user_admin)
        self.assertTrue(conn.api_key_set)
        conn.action_clear_api_key()
        conn.invalidate_recordset()
        self.assertFalse(conn.api_key_set)
        self.assertFalse(conn.sudo().api_key)
        with self.assertRaises(AccessError):
            self.connection_anthropic.with_user(self.user_internal).action_clear_api_key()
        self.assertEqual(self.connection_anthropic.sudo().api_key, "sk-ant-test-456")
