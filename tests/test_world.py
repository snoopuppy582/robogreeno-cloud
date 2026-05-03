from simulator.core.carrier import Carrier
from simulator.core.greenhouse import Greenhouse, Node
from simulator.core.spider import Spider
from simulator.core.world import World
from simulator.dtn.epidemic import EpidemicRouter


def _simple_world() -> World:
    n0 = Node(id="n0", x=0.0, y=0.0, hotspot=0.0)
    n1 = Node(id="n1", x=1.0, y=0.0, hotspot=0.0)
    gh = Greenhouse(width=5, height=5, nodes=[n0, n1], edges=[("n0", "n1")])
    spiders  = [Spider(id="S0", node=n0, storage_capacity=1_000_000)]
    carriers = [Carrier(id="C0", node=n0, storage_capacity=10_000_000)]
    return World(greenhouse=gh, spiders=spiders, carriers=carriers, router=EpidemicRouter())


def test_world_step_increments_tick():
    world = _simple_world()
    world.step()
    assert world.tick == 1


def test_spider_accumulates_data_over_time():
    world = _simple_world()
    for _ in range(10):
        world.step()
    assert world.spiders[0].storage_used > 0


def test_carrier_receives_dump_when_in_range():
    world = _simple_world()
    spider  = world.spiders[0]
    carrier = world.carriers[0]
    # Force spider onto carrier's node and fill storage
    spider.node = carrier.node
    spider.storage_used = spider.storage_capacity * 0.8
    initial_carrier_storage = carrier.storage_used
    world._run_wifi_dumps()
    assert carrier.storage_used > initial_carrier_storage
    assert spider.storage_ratio < 0.8
