from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

if TYPE_CHECKING:
    from ..core.world import World

_COLORS = {
    "bg":       (20,  40,  20),
    "path":     (60,  100, 60),
    "node":     (80,  130, 80),
    "hotspot":  (180, 60,  60),
    "spider":   (100, 200, 100),
    "carrier":  (200, 150, 50),
    "dead":     (70,  70,  70),
    "text":     (220, 220, 220),
    "battery":  (0,   200, 0),
}

SCALE = 60   # pixels per greenhouse unit
MARGIN = 50


class Renderer:
    def __init__(self, world: "World", fps: int = 10):
        pygame.init()
        w = int(world.greenhouse.width  * SCALE + 2 * MARGIN)
        h = int(world.greenhouse.height * SCALE + 2 * MARGIN)
        self.screen = pygame.display.set_mode((w, h))
        pygame.display.set_caption("RoboGreeno Simulator")
        self.clock = pygame.time.Clock()
        self.font  = pygame.font.SysFont("monospace", 11)
        self.fps   = fps

    def _px(self, x: float, y: float) -> tuple[int, int]:
        return (int(x * SCALE + MARGIN), int(y * SCALE + MARGIN))

    def draw(self, world: "World") -> bool:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return False

        self.screen.fill(_COLORS["bg"])

        nm = {n.id: n for n in world.greenhouse.nodes}

        # Edges
        for a_id, b_id in world.greenhouse.edges:
            pygame.draw.line(
                self.screen, _COLORS["path"],
                self._px(nm[a_id].x, nm[a_id].y),
                self._px(nm[b_id].x, nm[b_id].y), 2,
            )

        # Nodes
        for node in world.greenhouse.nodes:
            color = _COLORS["hotspot"] if node.hotspot > 0.5 else _COLORS["node"]
            pygame.draw.circle(self.screen, color, self._px(node.x, node.y), 5)

        # Carriers (squares)
        for c in world.carriers:
            pos = self._px(c.node.x, c.node.y)
            color = _COLORS["carrier"] if c.alive else _COLORS["dead"]
            pygame.draw.rect(self.screen, color, (pos[0] - 6, pos[1] - 6, 12, 12))

        # Spiders (circles) with battery bar
        for s in world.spiders:
            pos = self._px(s.node.x, s.node.y)
            color = _COLORS["spider"] if s.alive else _COLORS["dead"]
            pygame.draw.circle(self.screen, color, pos, 6)
            bar = int(s.battery * 12)
            pygame.draw.rect(self.screen, _COLORS["battery"], (pos[0] - 6, pos[1] - 10, bar, 3))

        # HUD
        summary = world.metrics.summary()
        hud = self.font.render(
            f"tick={world.tick}  transfers={summary['total_transfers']}"
            f"  {summary['total_bytes']/1024:.1f} KB transferred",
            True, _COLORS["text"],
        )
        self.screen.blit(hud, (5, 5))

        pygame.display.flip()
        self.clock.tick(self.fps)
        return True
