from __future__ import annotations

from .base import DTNRouter


class EpidemicRouter(DTNRouter):
    """
    Epidemic routing: on contact, each agent receives every message it
    does not already hold. Maximises delivery ratio at the cost of
    buffer and bandwidth.
    """

    def on_contact(self, agent_a, agent_b, tick: int) -> None:
        a_ids = {m["id"] for m in agent_a.message_buffer}
        b_ids = {m["id"] for m in agent_b.message_buffer}

        for msg in agent_a.message_buffer:
            if msg["id"] not in b_ids:
                agent_b.message_buffer.append(dict(msg))

        for msg in agent_b.message_buffer:
            if msg["id"] not in a_ids:
                agent_a.message_buffer.append(dict(msg))
