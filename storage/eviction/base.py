from __future__ import annotations

from abc import ABC, abstractmethod


class EvictionPolicy(ABC):
    @abstractmethod
    def evict(self, items: list[dict], free_bytes: float) -> list[dict]:
        """Return the subset of items to delete to free at least free_bytes."""
        ...
