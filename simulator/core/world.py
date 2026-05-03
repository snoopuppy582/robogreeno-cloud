from __future__ import annotations

import random
from dataclasses import dataclass, field

from ..dtn.base import DTNRouter
from ..metrics.collector import MetricsCollector
from .carrier import Carrier
from .greenhouse import Greenhouse
from .spider import Spider


@dataclass
class World:
    greenhouse: Greenhouse
    spiders: list[Spider]
    carriers: list[Carrier]
    router: DTNRouter
    metrics: MetricsCollector = field(default_factory=MetricsCollector)
    tick: int = 0

    def step(self) -> None:
        self._move_agents()
        self._accumulate_data()
        self._run_ble_exchanges()
        self._run_wifi_dumps()
        self._drain_movement_battery()
        self.metrics.record(self)
        self.tick += 1

    # ------------------------------------------------------------------

    def _move_agents(self) -> None:
        for agent in self.spiders + self.carriers:
            if not agent.alive:
                continue
            neighbors = self.greenhouse.neighbors(agent.node)
            if neighbors:
                agent.node = random.choice(neighbors)

    def _accumulate_data(self) -> None:
        for spider in self.spiders:
            if not spider.alive:
                continue
            # Hotspot areas yield more data (exponential burst)
            burst = 1.0 + spider.node.hotspot * random.expovariate(1.0)
            spider.accumulate_data(1024 * burst)  # ~1 KB/tick baseline
            spider.drain_battery(0.001)

    def _run_ble_exchanges(self) -> None:
        all_agents = self.spiders + self.carriers
        for agent in all_agents:
            if not agent.alive:
                continue
            in_range = self.greenhouse.agents_in_range(agent, all_agents, agent.ble_radius)
            for other in in_range:
                if other.alive:
                    self.router.on_contact(agent, other, self.tick)

    def _run_wifi_dumps(self) -> None:
        for carrier in self.carriers:
            if not carrier.alive:
                continue
            for spider in self.spiders:
                if not spider.alive or not spider.needs_carrier:
                    continue
                dist = self.greenhouse.distance(carrier.node, spider.node)
                if dist <= carrier.wifi_radius:
                    transferred = carrier.receive_dump(spider)
                    if transferred > 0:
                        self.metrics.record_transfer(spider.id, carrier.id, transferred, self.tick)

    def _drain_movement_battery(self) -> None:
        for agent in self.spiders + self.carriers:
            agent.drain_battery(0.0005)
