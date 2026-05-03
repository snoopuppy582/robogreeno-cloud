import time

from storage.eviction.lru import LRUEviction
from storage.eviction.priority import PriorityEviction


def test_lru_evicts_oldest_first():
    now = time.time()
    items = [
        {"id": "old", "last_accessed": now - 100, "size_bytes": 50},
        {"id": "new", "last_accessed": now - 10,  "size_bytes": 50},
    ]
    evicted = LRUEviction().evict(items, free_bytes=50)
    assert len(evicted) == 1
    assert evicted[0]["id"] == "old"


def test_lru_evicts_enough_to_meet_target():
    now = time.time()
    items = [{"id": str(i), "last_accessed": now - i * 10, "size_bytes": 20} for i in range(5)]
    evicted = LRUEviction().evict(items, free_bytes=50)
    assert sum(e["size_bytes"] for e in evicted) >= 50


def test_priority_evicts_old_data_from_healthy_spider():
    now = time.time()
    items = [
        {"id": "old_healthy", "timestamp": now - 200, "spider_battery": 0.9, "size_bytes": 50},
        {"id": "new_sick",    "timestamp": now - 10,  "spider_battery": 0.1, "size_bytes": 50},
    ]
    evicted = PriorityEviction().evict(items, free_bytes=50)
    assert evicted[0]["id"] == "old_healthy"
