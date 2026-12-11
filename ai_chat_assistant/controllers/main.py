from odoo import http
from odoo.exceptions import AccessError
from odoo.http import request

MESSAGE_MAX_LENGTH = 4000


class AiChatController(http.Controller):

    @http.route("/ai_chat/send", type="jsonrpc", auth="user", methods=["POST"])
    def send(self, message=None):
        # auth="user" also lets portal users in.
        if not request.env.user._is_internal():
            raise AccessError(request.env._("The AI chat is for internal users only."))
        message = message.strip()[:MESSAGE_MAX_LENGTH] if isinstance(message, str) else ""
        if not message:
            return {"reply": ""}
        return {"reply": request.env["ai.chat.engine"]._generate_reply(message)}
