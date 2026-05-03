from __future__ import annotations

import math
from dataclasses import dataclass, field


@dataclass
class Node:
    id: str
    x: float
    y: float
    hotspot: float = 0.0  # 0–1 probability multiplier for data-accumulation events


@dataclass
class Greenhouse:
    width: float
    height: float
    nodes: list[Node] = field(default_factory=list)
    edges: list[tuple[str, str]] = field(default_factory=list)

    def _node_map(self) -> dict[str, Node]:
        return {n.id: n for n in self.nodes}

    def neighbors(self, node: Node) -> list[Node]:
        nm = self._node_map()
        result = []
        for a, b in self.edges:
            if a == node.id:
                result.append(nm[b])
            elif b == node.id:
                result.append(nm[a])
        return result

    def distance(self, a: Node, b: Node) -> float:
        return math.hypot(a.x - b.x, a.y - b.y)

    def agents_in_range(self, source, all_agents: list, radius: float) -> list:
        return [
            a for a in all_agents
            if a is not source and self.distance(source.node, a.node) <= radius
        ]
