"""Blur effects — Gaussian, motion, radial, zoom blur."""

from __future__ import annotations

from typing import Tuple

from PIL import Image as PILImage, ImageFilter


class BlurEffect:
    """Base blur effect."""
    def apply(self, frame: PILImage.Image, time: float) -> PILImage.Image:
        return frame


class GaussianBlur(BlurEffect):
    """Gaussian blur with configurable radius."""

    def __init__(self, radius: float = 5, animated: bool = False):
        self.radius = radius
        self.animated = animated

    def apply(self, frame: PILImage.Image, time: float) -> PILImage.Image:
        r = self.radius
        if self.animated:
            import math
            r = self.radius * (0.5 + 0.5 * math.sin(time * 2))
        if r <= 0:
            return frame
        return frame.filter(ImageFilter.GaussianBlur(radius=r))


class MotionBlur(BlurEffect):
    """Motion blur in a direction."""

    def __init__(self, angle: float = 0, strength: int = 10):
        self.angle = angle
        self.strength = strength

    def apply(self, frame: PILImage.Image, time: float) -> PILImage.Image:
        import math
        # Create motion blur kernel
        w, h = frame.size
        rad = math.radians(self.angle)
        dx = math.cos(rad)
        dy = math.sin(rad)

        result = frame.copy()
        for i in range(1, self.strength):
            offset_x = int(dx * i)
            offset_y = int(dy * i)
            shifted = frame.copy()
            result = PILImage.blend(result, shifted, 0.3)
        return result.filter(ImageFilter.GaussianBlur(radius=self.strength / 3))


class RadialBlur(BlurEffect):
    """Radial/zoom blur effect."""

    def __init__(self, strength: float = 5, center: Tuple[float, float] = (0.5, 0.5)):
        self.strength = strength
        self.center = center

    def apply(self, frame: PILImage.Image, time: float) -> PILImage.Image:
        # Approximate radial blur with multiple scaled blends
        import numpy as np
        w, h = frame.size
        cx = int(self.center[0] * w)
        cy = int(self.center[1] * h)

        result = np.array(frame, dtype=np.float32)
        for i in range(1, int(self.strength) + 1):
            scale = 1 + i * 0.01
            new_w, new_h = int(w * scale), int(h * scale)
            scaled = frame.resize((new_w, new_h), PILImage.LANCZOS)
            left = (new_w - w) // 2
            top = (new_h - h) // 2
            cropped = scaled.crop((left, top, left + w, top + h))
            result += np.array(cropped, dtype=np.float32) * (0.5 / self.strength)

        result /= (1 + self.strength * 0.5)
        return PILImage.fromarray(np.clip(result, 0, 255).astype(np.uint8))
