from __future__ import annotations

from .base import EvictionPolicy


class LRUEviction(EvictionPolicy):
    def evict(self, items: list[dict], free_bytes: float) -> list[dict]:
        sorted_items = sorted(items, key=lambda x: x["last_accessed"])
        evicted, freed = [], 0.0
        for item in sorted_items:
            if freed >= free_bytes:
                break
            evicted.append(item)
            freed += item["size_bytes"]
        return evicted
