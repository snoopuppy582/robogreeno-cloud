from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class MetricsCollector:
    transfers: list[dict] = field(default_factory=list)
    snapshots: list[dict] = field(default_factory=list)

    def record(self, world) -> None:
        self.snapshots.append({
            "tick": world.tick,
            "spiders": [
                {"id": s.id, "battery": round(s.battery, 3),
                 "storage_ratio": round(s.storage_ratio, 3)}
                for s in world.spiders
            ],
            "carriers": [
                {"id": c.id, "battery": round(c.battery, 3)}
                for c in world.carriers
            ],
        })

    def record_transfer(self, spider_id: str, carrier_id: str, bytes_: float, tick: int) -> None:
        self.transfers.append({
            "tick": tick,
            "spider": spider_id,
            "carrier": carrier_id,
            "bytes": bytes_,
        })

    def summary(self) -> dict:
        return {
            "total_transfers": len(self.transfers),
            "total_bytes": sum(t["bytes"] for t in self.transfers),
            "ticks_recorded": len(self.snapshots),
        }
