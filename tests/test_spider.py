from simulator.core.greenhouse import Node
from simulator.core.spider import Spider


def _node() -> Node:
    return Node(id="n0", x=0.0, y=0.0)


def test_storage_ratio():
    spider = Spider(id="S0", node=_node(), storage_capacity=100.0)
    spider.accumulate_data(60.0)
    assert spider.storage_ratio == 0.60
    assert spider.needs_carrier


def test_storage_capped_at_capacity():
    spider = Spider(id="S0", node=_node(), storage_capacity=100.0)
    spider.accumulate_data(999.0)
    assert spider.storage_used == 100.0


def test_battery_floor():
    spider = Spider(id="S0", node=_node(), storage_capacity=100.0)
    spider.drain_battery(999.0)
    assert spider.battery == 0.0
    assert not spider.alive


def test_clear_storage():
    spider = Spider(id="S0", node=_node(), storage_capacity=100.0)
    spider.accumulate_data(80.0)
    freed = spider.clear_storage(50.0)
    assert freed == 50.0
    assert spider.storage_used == 30.0
