from simulator.core.world import World


def test_world_step_increments_tick(small_world: World):
    small_world.step()
    assert small_world.tick == 1


def test_spider_accumulates_data_over_time(small_world: World):
    for _ in range(10):
        small_world.step()
    assert small_world.spiders[0].storage_used > 0


def test_carrier_receives_dump_when_in_range(small_world: World):
    spider = small_world.spiders[0]
    carrier = small_world.carriers[0]
    # Force spider onto carrier's node and fill storage
    spider.node = carrier.node
    spider.storage_used = spider.storage_capacity * 0.8
    initial_carrier_storage = carrier.storage_used
    small_world._run_wifi_dumps()
    assert carrier.storage_used > initial_carrier_storage
    assert spider.storage_ratio < 0.8


def test_loaded_world_uses_default_config(loaded_world: World):
    assert loaded_world.greenhouse.nodes
    assert loaded_world.spiders
    assert loaded_world.carriers
