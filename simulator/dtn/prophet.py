from __future__ import annotations

from collections import defaultdict

from .base import DTNRouter

# PRoPHET tuning constants (Lindgren et al. 2003)
_P_INIT = 0.75
_BETA = 0.25
_GAMMA = 0.98   # ageing factor (applied per tick externally if needed)


class PRoPHETRouter(DTNRouter):
    """
    PRoPHET: each node tracks delivery predictability P(a,b) — the
    probability it will eventually deliver a message to b. On contact
    probabilities are updated and messages are forwarded only when the
    peer has higher predictability for the destination.
    """

    def __init__(self):
        self._p: dict[str, dict[str, float]] = defaultdict(lambda: defaultdict(float))

    def on_contact(self, agent_a, agent_b, tick: int) -> None:
        a, b = agent_a.id, agent_b.id

        # Direct encounter update
        self._p[a][b] = self._p[a][b] + (1 - self._p[a][b]) * _P_INIT
        self._p[b][a] = self._p[b][a] + (1 - self._p[b][a]) * _P_INIT

        # Transitivity: a learns from b's neighbourhood
        for c, p_bc in list(self._p[b].items()):
            if c != a:
                self._p[a][c] = max(self._p[a][c], self._p[a][b] * p_bc * _BETA)

        # Forward messages where peer has higher P for the destination
        b_ids = {m["id"] for m in agent_b.message_buffer}
        for msg in agent_a.message_buffer:
            dest = msg.get("dest")
            if dest and msg["id"] not in b_ids:
                if self._p[b][dest] > self._p[a][dest]:
                    agent_b.message_buffer.append(dict(msg))
