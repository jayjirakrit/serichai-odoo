from unittest.mock import patch

from odoo.exceptions import UserError
from odoo.tests import HttpCase, JsonRpcException, new_test_user, tagged
from odoo.tools import mute_logger


@tagged("post_install", "-at_install")
class TestAiChatController(HttpCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        new_test_user(cls.env, "ai_chat_internal", groups="base.group_user")
        new_test_user(cls.env, "ai_chat_portal", groups="base.group_portal")

    def _send(self, message, login="ai_chat_internal"):
        self.authenticate(login, login)
        return self.make_jsonrpc_request("/ai_chat/send", {"message": message})

    def _patch_engine(self, **kwargs):
        return patch.object(self.env.registry["ai.chat.engine"], "_generate_reply", autospec=True, **kwargs)

    def test_stub_reply(self):
        self.assertEqual(self._send("  สวัสดี  "), {"reply": "(stub) You said: สวัสดี"})

    def test_engine_override_changes_reply(self):
        with self._patch_engine(return_value="from provider"):
            self.assertEqual(self._send("hello"), {"reply": "from provider"})

    def test_blank_or_non_text_message(self):
        with self._patch_engine() as generate:
            for message in ("", "   ", None, 12, ["a"]):
                self.assertEqual(self._send(message), {"reply": ""})
        generate.assert_not_called()

    def test_message_is_truncated(self):
        with self._patch_engine(return_value="ok") as generate:
            self._send("a" * 5000)
        self.assertEqual(len(generate.call_args.args[1]), 4000)

    @mute_logger("odoo.http")
    def test_provider_error_is_an_rpc_error(self):
        with self._patch_engine(side_effect=UserError("boom")), self.assertRaises(JsonRpcException):
            self._send("hello")

    @mute_logger("odoo.http")
    def test_portal_user_is_refused(self):
        with self._patch_engine() as generate, self.assertRaisesRegex(JsonRpcException, "AccessError"):
            self._send("hello", login="ai_chat_portal")
        generate.assert_not_called()

    @mute_logger("odoo.http")
    def test_anonymous_is_refused(self):
        self.authenticate(None, None)
        with self._patch_engine() as generate, self.assertRaises(JsonRpcException):
            self.make_jsonrpc_request("/ai_chat/send", {"message": "hello"})
        generate.assert_not_called()
