"""Glow and neon effects."""

from __future__ import annotations

from typing import Tuple

from PIL import Image as PILImage, ImageFilter


class Glow:
    """Glow effect — adds a soft glow around bright areas."""

    def __init__(self, color: Tuple = (255, 255, 255, 128), radius: float = 10, intensity: float = 1.0):
        self.color = color
        self.radius = radius
        self.intensity = intensity

    def apply(self, frame: PILImage.Image, time: float) -> PILImage.Image:
        glow_layer = frame.copy()
        glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=self.radius))

        # Tint the glow
        if self.color != (255, 255, 255, 128):
            tint = PILImage.new("RGBA", frame.size, self.color)
            glow_layer = PILImage.alpha_composite(glow_layer.convert("RGBA"), tint)

        # Blend with original
        import numpy as np
        base = np.array(frame.convert("RGBA"), dtype=np.float32)
        glow = np.array(glow_layer.convert("RGBA"), dtype=np.float32)
        result = np.clip(base + glow * self.intensity * 0.5, 0, 255)
        return PILImage.fromarray(result.astype(np.uint8), "RGBA")


class NeonGlow:
    """Neon glow effect — colored glow with bright edges."""

    def __init__(self, color: Tuple = (0, 255, 255, 255), radius: float = 15, intensity: float = 1.5):
        self.color = color
        self.radius = radius
        self.intensity = intensity

    def apply(self, frame: PILImage.Image, time: float) -> PILImage.Image:
        # Edge detection
        edges = frame.convert("L").filter(ImageFilter.FIND_EDGES)
        edges_rgba = edges.convert("RGBA")

        # Tint edges
        tint = PILImage.new("RGBA", frame.size, self.color)
        import numpy as np
        edge_arr = np.array(edges_rgba, dtype=np.float32)
        tint_arr = np.array(tint, dtype=np.float32)
        neon = np.zeros_like(edge_arr)
        for c in range(3):
            neon[:, :, c] = edge_arr[:, :, 0] / 255.0 * tint_arr[:, :, c]
        neon[:, :, 3] = edge_arr[:, :, 0] * (tint_arr[:, :, 3] / 255.0)
        neon_img = PILImage.fromarray(np.clip(neon, 0, 255).astype(np.uint8), "RGBA")

        # Blur for glow
        neon_blur = neon_img.filter(ImageFilter.GaussianBlur(radius=self.radius))

        # Composite
        result = frame.convert("RGBA").copy()
        result = PILImage.alpha_composite(result, neon_blur)
        result = PILImage.alpha_composite(result, neon_img)
        return result
