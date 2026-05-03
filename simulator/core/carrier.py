from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .greenhouse import Node


@dataclass
class Carrier:
    id: str
    node: "Node"
    storage_capacity: float       # bytes — larger than Spider
    battery: float = 1.0
    storage_used: float = 0.0
    wifi_radius: float = 10.0     # metres — range for bulk Wi-Fi dump
    ble_radius: float = 5.0
    message_buffer: list = field(default_factory=list)

    def drain_battery(self, amount: float) -> None:
        self.battery = max(0.0, self.battery - amount)

    def receive_dump(self, spider) -> float:
        """Pull all spider storage into carrier over simulated Wi-Fi session."""
        available = self.storage_capacity - self.storage_used
        transferred = min(spider.storage_used, available)
        self.storage_used += transferred
        spider.storage_used -= transferred
        return transferred

    @property
    def alive(self) -> bool:
        return self.battery > 0.0
