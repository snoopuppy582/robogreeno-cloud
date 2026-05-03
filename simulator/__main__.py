"""Entry point: python -m simulator [--config path/to/config.yaml] [--headless]"""
from __future__ import annotations

import argparse
import math
import random

import yaml

from .core.carrier import Carrier
from .core.greenhouse import Greenhouse, Node
from .core.spider import Spider
from .core.world import World
from .dtn.epidemic import EpidemicRouter
from .dtn.prophet import PRoPHETRouter
from .dtn.spray_and_wait import SprayAndWaitRouter
from .visualization.renderer import Renderer

_ROUTERS = {
    "epidemic":       lambda cfg: EpidemicRouter(),
    "prophet":        lambda cfg: PRoPHETRouter(),
    "spray_and_wait": lambda cfg: SprayAndWaitRouter(
        copies=cfg["dtn"]["spray_and_wait_copies"]
    ),
}


def _build_greenhouse(cfg: dict) -> Greenhouse:
    gh = cfg["greenhouse"]
    rng = random.Random(42)

    # Place nodes on a rough grid with jitter
    cols, rows = 5, 4
    nodes = []
    for r in range(rows):
        for c in range(cols):
            nid = f"n{r * cols + c}"
            x = c * (gh["width"] / (cols - 1))
            y = r * (gh["height"] / (rows - 1))
            hotspot = rng.random() if len(nodes) < gh["hotspot_count"] else 0.0
            nodes.append(Node(id=nid, x=x, y=y, hotspot=hotspot))

    # Connect nearby nodes
    edges = []
    for i, a in enumerate(nodes):
        for b in nodes[i + 1:]:
            if math.hypot(a.x - b.x, a.y - b.y) <= gh["width"] / (cols - 1) * 1.5:
                edges.append((a.id, b.id))

    return Greenhouse(width=gh["width"], height=gh["height"], nodes=nodes, edges=edges)


def _build_world(cfg: dict) -> World:
    greenhouse = _build_greenhouse(cfg)
    nodes = greenhouse.nodes

    sp = cfg["spiders"]
    spiders = [
        Spider(
            id=f"S{i}",
            node=random.choice(nodes),
            storage_capacity=sp["storage_capacity_mb"] * 1024 * 1024,
            ble_radius=sp["ble_radius_m"],
        )
        for i in range(sp["count"])
    ]

    ca = cfg["carriers"]
    carriers = [
        Carrier(
            id=f"C{i}",
            node=random.choice(nodes),
            storage_capacity=ca["storage_capacity_mb"] * 1024 * 1024,
            wifi_radius=ca["wifi_radius_m"],
            ble_radius=ca["ble_radius_m"],
        )
        for i in range(ca["count"])
    ]

    router = _ROUTERS[cfg["dtn"]["algorithm"]](cfg)
    return World(greenhouse=greenhouse, spiders=spiders, carriers=carriers, router=router)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="simulator/config/default.yaml")
    parser.add_argument("--headless", action="store_true", help="Run without visualization")
    args = parser.parse_args()

    with open(args.config) as f:
        cfg = yaml.safe_load(f)

    world = _build_world(cfg)
    ticks = cfg["simulation"]["ticks"]

    if args.headless:
        for _ in range(ticks):
            world.step()
    else:
        renderer = Renderer(world, fps=cfg["simulation"]["fps"])
        for _ in range(ticks):
            world.step()
            if not renderer.draw(world):
                break

    summary = world.metrics.summary()
    print(f"Done — {summary['total_transfers']} transfers, "
          f"{summary['total_bytes'] / 1024:.1f} KB delivered in {world.tick} ticks")


if __name__ == "__main__":
    main()
