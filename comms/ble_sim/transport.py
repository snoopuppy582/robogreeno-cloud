"""
BLE transport abstraction.

InMemoryBLE is used by the simulator. The Embedded team provides a real
implementation for RPi that conforms to the same BLETransport interface.
"""
from __future__ import annotations

from abc import ABC, abstractmethod


class BLETransport(ABC):
    @abstractmethod
    def broadcast(self, sender_id: str, payload: bytes) -> None:
        ...

    @abstractmethod
    def receive(self, receiver_id: str) -> list[bytes]:
        ...


class InMemoryBLE(BLETransport):
    """Simulation-mode BLE: range enforcement is handled by World._run_ble_exchanges."""

    def __init__(self):
        self._inbox: dict[str, list[bytes]] = {}

    def broadcast(self, sender_id: str, payload: bytes) -> None:
        pass  # World drives delivery; this is a no-op in sim mode

    def receive(self, receiver_id: str) -> list[bytes]:
        return self._inbox.pop(receiver_id, [])

    def deliver(self, receiver_id: str, payload: bytes) -> None:
        self._inbox.setdefault(receiver_id, []).append(payload)
