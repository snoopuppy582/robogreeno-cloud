from __future__ import annotations

from abc import ABC, abstractmethod


class DTNRouter(ABC):
    """
    Pluggable routing strategy for Delay/Disruption-Tolerant Networking.

    Implement on_contact() to define how two agents exchange messages
    whenever they come within BLE range of each other.
    """

    @abstractmethod
    def on_contact(self, agent_a, agent_b, tick: int) -> None:
        ...
