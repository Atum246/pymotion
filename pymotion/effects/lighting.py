"""Lighting effects — point light, spotlight, ambient, directional, lens flare."""

from __future__ import annotations

import math
from typing import Tuple

import numpy as np
from PIL import Image as PILImage, ImageFilter, ImageDraw


class LightEffect:
    def apply(self, frame: PILImage.Image, time: float) -> PILImage.Image:
        return frame


class PointLight(LightEffect):
    """Point light source."""
    def __init__(self, position: Tuple[float, float] = (0.5, 0.5), color: Tuple = (255, 255, 200),
                 intensity: float = 1.0, radius: float = 300):
        self.position = position
        self.color = color
        self.intensity = intensity
        self.radius = radius

    def apply(self, frame, time):
        w, h = frame.size
        cx = int(self.position[0] * w)
        cy = int(self.position[1] * h)
        Y, X = np.ogrid[:h, :w]
        dist = np.sqrt((X - cx)**2 + (Y - cy)**2)
        falloff = np.clip(1 - dist / self.radius, 0, 1) ** 2 * self.intensity

        light = np.zeros((h, w, 4), dtype=np.float32)
        for c in range(3):
            light[:, :, c] = self.color[c] * falloff
        light[:, :, 3] = falloff * 150

        light_img = PILImage.fromarray(np.clip(light, 0, 255).astype(np.uint8), "RGBA")
        result = frame.convert("RGBA").copy()
        result = PILImage.alpha_composite(result, light_img)
        return result


class SpotLight(LightEffect):
    """Spotlight with cone."""
    def __init__(self, position: Tuple[float, float] = (0.5, 0.3), direction: float = 90,
                 cone_angle: float = 30, color: Tuple = (255, 255, 200), intensity: float = 1.5):
        self.position = position
        self.direction = direction
        self.cone_angle = cone_angle
        self.color = color
        self.intensity = intensity

    def apply(self, frame, time):
        w, h = frame.size
        cx = int(self.position[0] * w)
        cy = int(self.position[1] * h)
        Y, X = np.ogrid[:h, :w]
        angles = np.degrees(np.arctan2(Y - cy, X - cx)) + 180
        dir_angle = (self.direction + 180) % 360
        angle_diff = np.abs(angles - dir_angle)
        angle_diff = np.minimum(angle_diff, 360 - angle_diff)
        falloff = np.clip(1 - angle_diff / self.cone_angle, 0, 1) ** 1.5

        dist = np.sqrt((X - cx)**2 + (Y - cy)**2)
        dist_falloff = np.clip(1 - dist / (max(w, h) * 0.8), 0, 1)
        combined = falloff * dist_falloff * self.intensity

        light = np.zeros((h, w, 4), dtype=np.float32)
        for c in range(3):
            light[:, :, c] = self.color[c] * combined
        light[:, :, 3] = combined * 120

        light_img = PILImage.fromarray(np.clip(light, 0, 255).astype(np.uint8), "RGBA")
        return PILImage.alpha_composite(frame.convert("RGBA"), light_img)


class AmbientLight(LightEffect):
    """Ambient light — overall brightness/color tint."""
    def __init__(self, color: Tuple = (255, 255, 255), intensity: float = 0.2):
        self.color = color
        self.intensity = intensity

    def apply(self, frame, time):
        overlay = PILImage.new("RGBA", frame.size,
                               (self.color[0], self.color[1], self.color[2],
                                int(self.intensity * 100)))
        return PILImage.alpha_composite(frame.convert("RGBA"), overlay)


class DirectionalLight(LightEffect):
    """Directional light from an angle."""
    def __init__(self, angle: float = 45, color: Tuple = (255, 255, 200), intensity: float = 0.3):
        self.angle = angle
        self.color = color
        self.intensity = intensity

    def apply(self, frame, time):
        w, h = frame.size
        rad = math.radians(self.angle)
        Y, X = np.mgrid[:h, :w]
        gradient = (X * math.cos(rad) + Y * math.sin(rad)) / max(w, h)
        gradient = (gradient - gradient.min()) / (gradient.max() - gradient.min() + 1e-6)

        light = np.zeros((h, w, 4), dtype=np.float32)
        for c in range(3):
            light[:, :, c] = self.color[c] * gradient * self.intensity
        light[:, :, 3] = gradient * self.intensity * 80

        light_img = PILImage.fromarray(np.clip(light, 0, 255).astype(np.uint8), "RGBA")
        return PILImage.alpha_composite(frame.convert("RGBA"), light_img)


class LightRays(LightEffect):
    """God rays / light rays from a point."""
    def __init__(self, position: Tuple[float, float] = (0.5, 0.1), color: Tuple = (255, 255, 200),
                 intensity: float = 0.5, num_rays: int = 12, ray_length: float = 400):
        self.position = position
        self.color = color
        self.intensity = intensity
        self.num_rays = num_rays
        self.ray_length = ray_length

    def apply(self, frame, time):
        w, h = frame.size
        cx = int(self.position[0] * w)
        cy = int(self.position[1] * h)

        rays = PILImage.new("RGBA", (w, h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(rays)

        for i in range(self.num_rays):
            angle = (2 * math.pi * i / self.num_rays) + time * 0.3
            for r in range(0, int(self.ray_length), 5):
                x = int(cx + r * math.cos(angle))
                y = int(cy + r * math.sin(angle))
                alpha = int(self.intensity * 60 * (1 - r / self.ray_length))
                if alpha > 0:
                    draw.ellipse([x - 3, y - 3, x + 3, y + 3],
                                 fill=(*self.color[:3], min(255, alpha)))

        return PILImage.alpha_composite(frame.convert("RGBA"), rays)


class LensFlare(LightEffect):
    """Camera lens flare effect."""
    def __init__(self, position: Tuple[float, float] = (0.7, 0.3), color: Tuple = (255, 255, 200)):
        self.position = position
        self.color = color

    def apply(self, frame, time):
        w, h = frame.size
        cx = int(self.position[0] * w)
        cy = int(self.position[1] * h)

        flare = PILImage.new("RGBA", (w, h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(flare)

        # Main flare circle
        r = 30
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(*self.color[:3], 60))

        # Smaller flare elements along the line from center
        fcx, fcy = w // 2, h // 2
        for i in range(5):
            t = 0.3 + i * 0.15
            fx = int(fcx + (cx - fcx) * t * 2)
            fy = int(fcy + (cy - fcy) * t * 2)
            fr = int(10 + i * 5)
            alpha = int(30 - i * 5)
            if alpha > 0:
                draw.ellipse([fx - fr, fy - fr, fx + fr, fy + fr],
                             fill=(*self.color[:3], max(0, alpha)))

        # Starburst
        for i in range(6):
            angle = math.pi * i / 3
            length = 60
            ex = int(cx + length * math.cos(angle))
            ey = int(cy + length * math.sin(angle))
            draw.line([(cx, cy), (ex, ey)], fill=(*self.color[:3], 40), width=2)

        return PILImage.alpha_composite(frame.convert("RGBA"), flare)
