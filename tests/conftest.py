from pathlib import Path

import pytest
import yaml

from simulator.__main__ import _build_world
from simulator.core.carrier import Carrier
from simulator.core.greenhouse import Greenhouse, Node
from simulator.core.spider import Spider
from simulator.core.world import World
from simulator.dtn.epidemic import EpidemicRouter

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def small_world() -> World:
    n0 = Node(id="n0", x=0.0, y=0.0, hotspot=0.0)
    n1 = Node(id="n1", x=1.0, y=0.0, hotspot=0.0)
    greenhouse = Greenhouse(width=5, height=5, nodes=[n0, n1], edges=[("n0", "n1")])
    spiders = [Spider(id="S0", node=n0, storage_capacity=1_000_000)]
    carriers = [Carrier(id="C0", node=n0, storage_capacity=10_000_000)]
    return World(
        greenhouse=greenhouse,
        spiders=spiders,
        carriers=carriers,
        router=EpidemicRouter(),
    )


@pytest.fixture
def loaded_world() -> World:
    with (ROOT / "simulator/config/default.yaml").open(encoding="utf-8") as config_file:
        return _build_world(yaml.safe_load(config_file))

