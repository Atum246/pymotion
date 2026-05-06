"""Particle emitter component."""

from __future__ import annotations

import math
import random
from typing import List, Optional, Tuple

from PIL import Image as PILImage, ImageDraw

from pymotion.core.element import Element


class Particle:
    """Single particle."""
    def __init__(self, x, y, vx, vy, life, max_life, size, color, shape="circle"):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.life = life
        self.max_life = max_life
        self.size = size
        self.color = color
        self.shape = shape
        self.rotation = random.uniform(0, 360)
        self.rot_speed = random.uniform(-5, 5)
        self.gravity = 0
        self.drag = 0.99


class ParticleEmitter(Element):
    """Particle emitter — fire, smoke, rain, snow, confetti, sparks, etc.

    Highly configurable particle system with physics, colors, shapes, and behaviors.
    """

    # Preset configurations
    PRESETS = {
        "fire": {"count": 50, "speed": (1, 3), "size": (5, 15), "life": (0.5, 1.5),
                 "colors": [(255, 100, 0, 255), (255, 200, 0, 200), (255, 50, 0, 150)],
                 "gravity": -2, "spread": 30, "shape": "circle"},
        "smoke": {"count": 30, "speed": (0.5, 1.5), "size": (20, 50), "life": (2, 4),
                  "colors": [(100, 100, 100, 100), (150, 150, 150, 80), (80, 80, 80, 60)],
                  "gravity": -0.5, "spread": 20, "shape": "circle"},
        "rain": {"count": 100, "speed": (8, 15), "size": (2, 4), "life": (1, 2),
                 "colors": [(100, 150, 255, 150), (150, 200, 255, 120)],
                 "gravity": 5, "spread": 10, "shape": "line"},
        "snow": {"count": 60, "speed": (0.5, 2), "size": (3, 8), "life": (3, 6),
                 "colors": [(255, 255, 255, 200), (230, 230, 255, 180)],
                 "gravity": 0.3, "spread": 60, "shape": "circle"},
        "confetti": {"count": 80, "speed": (3, 8), "size": (5, 12), "life": (2, 4),
                     "colors": [(255, 0, 0, 255), (0, 255, 0, 255), (0, 0, 255, 255),
                                (255, 255, 0, 255), (255, 0, 255, 255), (0, 255, 255, 255)],
                     "gravity": 2, "spread": 90, "shape": "rect"},
        "sparks": {"count": 40, "speed": (3, 10), "size": (2, 5), "life": (0.3, 0.8),
                   "colors": [(255, 200, 50, 255), (255, 150, 0, 255), (255, 255, 100, 200)],
                   "gravity": 3, "spread": 60, "shape": "circle"},
        "stars": {"count": 50, "speed": (0.5, 2), "size": (3, 8), "life": (1, 3),
                  "colors": [(255, 255, 200, 200), (200, 200, 255, 180), (255, 200, 255, 160)],
                  "gravity": 0, "spread": 360, "shape": "star"},
        "bubbles": {"count": 30, "speed": (0.5, 2), "size": (10, 30), "life": (2, 5),
                    "colors": [(200, 220, 255, 80), (180, 200, 255, 60)],
                    "gravity": -1, "spread": 30, "shape": "circle"},
    }

    def __init__(
        self,
        preset: Optional[str] = None,
        x: float = 0,
        y: float = 0,
        width: float = 100,
        height: float = 100,
        count: int = 50,
        emit_rate: float = 0,
        speed: Tuple[float, float] = (1, 3),
        size: Tuple[float, float] = (5, 15),
        life: Tuple[float, float] = (0.5, 2),
        colors: Optional[List[Tuple]] = None,
        gravity: float = 0,
        spread: float = 360,
        direction: float = -90,
        shape: str = "circle",
        blend_mode: str = "normal",
        anchor: str = "top-left",
        z_index: int = 0,
        name: str = "",
        seed: int = 42,
        **kwargs,
    ):
        super().__init__(x=x, y=y, width=width, height=height, anchor=anchor, z_index=z_index, name=name, **kwargs)

        # Apply preset
        if preset and preset in self.PRESETS:
            p = self.PRESETS[preset]
            count = p.get("count", count)
            speed = p.get("speed", speed)
            size = p.get("size", size)
            life = p.get("life", life)
            colors = p.get("colors", colors)
            gravity = p.get("gravity", gravity)
            spread = p.get("spread", spread)
            shape = p.get("shape", shape)

        self._count = count
        self._emit_rate = emit_rate
        self._speed = speed
        self._size_range = size
        self._life = life
        self._colors = colors or [(255, 255, 255, 255)]
        self._gravity = gravity
        self._spread = spread
        self._direction = direction
        self._shape = shape
        self._seed = seed
        self._particles: List[Particle] = []
        self._last_time = -1
        self._initialized = False

    def _init_particles(self, w: int, h: int):
        """Initialize particles."""
        rng = random.Random(self._seed)
        self._particles = []
        cx, cy = w / 2, h / 2

        for _ in range(self._count):
            angle = math.radians(self._direction + rng.uniform(-self._spread / 2, self._spread / 2))
            speed = rng.uniform(*self._speed)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            px = cx + rng.uniform(-w / 4, w / 4)
            py = cy + rng.uniform(-h / 4, h / 4)
            max_life = rng.uniform(*self._life)
            p = Particle(
                x=px, y=py, vx=vx, vy=vy,
                life=rng.uniform(0, max_life), max_life=max_life,
                size=rng.uniform(*self._size_range),
                color=rng.choice(self._colors),
                shape=self._shape,
            )
            p.gravity = self._gravity
            self._particles.append(p)
        self._initialized = True

    def _update_particles(self, dt: float, w: int, h: int):
        """Update particle positions."""
        for p in self._particles:
            p.life += dt
            if p.life > p.max_life:
                # Respawn
                rng = random.Random(int(p.x * 1000 + p.y * 1000 + p.life * 100))
                cx, cy = w / 2, h / 2
                p.x = cx + rng.uniform(-w / 4, w / 4)
                p.y = cy + rng.uniform(-h / 4, h / 4)
                angle = math.radians(self._direction + rng.uniform(-self._spread / 2, self._spread / 2))
                speed = rng.uniform(*self._speed)
                p.vx = math.cos(angle) * speed
                p.vy = math.sin(angle) * speed
                p.life = 0
                p.max_life = rng.uniform(*self._life)
                p.size = rng.uniform(*self._size_range)
                p.color = rng.choice(self._colors)

            p.vy += p.gravity * dt
            p.vx *= p.drag
            p.vy *= p.drag
            p.x += p.vx
            p.y += p.vy
            p.rotation += p.rot_speed * dt

    def _render_content(self, time: float, size: Tuple[int, int]) -> Optional[PILImage.Image]:
        w, h = size
        if w <= 0 or h <= 0:
            return None

        if not self._initialized:
            self._init_particles(w, h)

        dt = time - self._last_time if self._last_time >= 0 else 0.033
        self._last_time = time
        self._update_particles(dt, w, h)

        canvas = PILImage.new("RGBA", (w, h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(canvas)

        for p in self._particles:
            life_progress = p.life / p.max_life
            alpha = int(p.color[3] * (1 - life_progress)) if len(p.color) > 3 else int(255 * (1 - life_progress))
            if alpha <= 0:
                continue

            color = (*p.color[:3], max(0, min(255, alpha)))
            sz = max(1, int(p.size * (1 - life_progress * 0.3)))

            if self._shape == "circle":
                x0, y0 = int(p.x - sz), int(p.y - sz)
                x1, y1 = int(p.x + sz), int(p.y + sz)
                draw.ellipse([x0, y0, x1, y1], fill=color)
            elif self._shape == "rect":
                x0, y0 = int(p.x - sz), int(p.y - sz)
                x1, y1 = int(p.x + sz), int(p.y + sz)
                draw.rectangle([x0, y0, x1, y1], fill=color)
            elif self._shape == "star":
                self._draw_star(draw, p.x, p.y, sz, color)
            elif self._shape == "line":
                draw.line([(p.x, p.y), (p.x + p.vx * 2, p.y + p.vy * 2)], fill=color, width=max(1, sz // 2))

        return canvas

    @staticmethod
    def _draw_star(draw, cx, cy, size, color):
        points = []
        for i in range(10):
            angle = math.pi * i / 5 - math.pi / 2
            r = size if i % 2 == 0 else size * 0.4
            points.append((cx + r * math.cos(angle), cy + r * math.sin(angle)))
        draw.polygon(points, fill=color)

    def __repr__(self) -> str:
        return f"ParticleEmitter(particles={self._count}, shape={self._shape!r})"
