import { Component, useEffect, useRef, useState } from "@odoo/owl";
import { _t } from "@web/core/l10n/translation";
import { rpc } from "@web/core/network/rpc";
import { registry } from "@web/core/registry";
import { useAutofocus } from "@web/core/utils/hooks";

export class AiChat extends Component {
    static template = "ai_chat_assistant.AiChat";
    static props = {};

    setup() {
        this.state = useState({ open: false, input: "", messages: [], loading: false });
        this.bodyRef = useRef("body");
        useAutofocus({ refName: "input" });
        // Keep the latest message in view.
        useEffect(
            (body) => {
                if (body) {
                    body.scrollTop = body.scrollHeight;
                }
            },
            () => [this.bodyRef.el, this.state.messages.length, this.state.loading]
        );
    }

    toggle() {
        this.state.open = !this.state.open;
    }

    onKeydown(ev) {
        // isComposing: Enter only confirms the input method's candidate.
        if (ev.key === "Enter" && !ev.shiftKey && !ev.isComposing) {
            ev.preventDefault();
            this.send();
        }
    }

    async send() {
        const text = this.state.input.trim();
        if (!text || this.state.loading) {
            return;
        }
        this.state.messages.push({ role: "user", content: text });
        this.state.input = "";
        this.state.loading = true;
        try {
            // silent: the chat shows its own progress line.
            const { reply } = await rpc("/ai_chat/send", { message: text }, { silent: true });
            this.state.messages.push({ role: "assistant", content: reply });
        } catch {
            this.state.messages.push({
                role: "error",
                content: _t("Something went wrong. Please try again."),
            });
        } finally {
            this.state.loading = false;
        }
    }
}

registry.category("systray").add("ai_chat_assistant.AiChat", { Component: AiChat }, { sequence: 1 });
