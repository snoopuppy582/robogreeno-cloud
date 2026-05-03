from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .greenhouse import Node


@dataclass
class Spider:
    id: str
    node: "Node"
    storage_capacity: float       # bytes — set from config (SD card size)
    battery: float = 1.0          # 0.0–1.0
    storage_used: float = 0.0     # bytes
    ble_radius: float = 5.0       # metres
    message_buffer: list = field(default_factory=list)

    def drain_battery(self, amount: float) -> None:
        self.battery = max(0.0, self.battery - amount)

    def accumulate_data(self, bytes_: float) -> None:
        self.storage_used = min(self.storage_capacity, self.storage_used + bytes_)

    def clear_storage(self, bytes_: float) -> float:
        freed = min(self.storage_used, bytes_)
        self.storage_used -= freed
        return freed

    @property
    def storage_ratio(self) -> float:
        return self.storage_used / self.storage_capacity

    @property
    def needs_carrier(self) -> bool:
        """Spider broadcasts a carrier-call when storage exceeds 60%."""
        return self.storage_ratio >= 0.60

    @property
    def alive(self) -> bool:
        return self.battery > 0.0
