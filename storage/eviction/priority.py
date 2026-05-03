from __future__ import annotations

import time

from .base import EvictionPolicy


class PriorityEviction(EvictionPolicy):
    """
    Evict data with highest score first.
    Score = age_seconds × (1 - spider_battery).
    Old data from healthy spiders is cheapest to lose (spider can re-collect).
    """

    def evict(self, items: list[dict], free_bytes: float) -> list[dict]:
        now = time.time()

        def score(item: dict) -> float:
            age = now - item.get("timestamp", now)
            health = item.get("spider_battery", 1.0)
            return age * (1.0 - health)

        sorted_items = sorted(items, key=score, reverse=True)
        evicted, freed = [], 0.0
        for item in sorted_items:
            if freed >= free_bytes:
                break
            evicted.append(item)
            freed += item["size_bytes"]
        return evicted
