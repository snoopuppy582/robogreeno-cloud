from __future__ import annotations

from .base import DTNRouter


class SprayAndWaitRouter(DTNRouter):
    """
    Spray-and-Wait: each message starts with L copies. On contact the
    holder gives floor(L/2) copies to the peer and keeps the rest.
    When only 1 copy remains the node waits for a direct delivery.
    Reduces replication overhead compared to Epidemic.
    """

    def __init__(self, copies: int = 4):
        self.initial_copies = copies

    def on_contact(self, agent_a, agent_b, tick: int) -> None:
        b_ids = {m["id"] for m in agent_b.message_buffer}

        for msg in agent_a.message_buffer:
            if msg["id"] not in b_ids:
                remaining = msg.get("copies_left", self.initial_copies)
                if remaining > 1:
                    give = remaining // 2
                    agent_b.message_buffer.append({**msg, "copies_left": give})
                    msg["copies_left"] = remaining - give
