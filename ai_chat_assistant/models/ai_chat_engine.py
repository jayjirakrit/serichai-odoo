from odoo import models


class AiChatEngine(models.AbstractModel):
    _name = "ai.chat.engine"
    _description = "AI Chat Engine (provider hook)"

    def _generate_reply(self, message):
        """Return the assistant's answer to the user's text.

        Provider modules override this. The PoC only echoes. Keep it private:
        a public method would be callable over RPC, past the route's checks.
        """
        return self.env._("(stub) You said: %s", message)
