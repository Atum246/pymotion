"""Vignette effect."""

from __future__ import annotations

from typing import Tuple
import numpy as np
from PIL import Image as PILImage


class Vignette:
    """Vignette — darkens edges of the frame."""

    def __init__(self, intensity: float = 0.5, color: Tuple = (0, 0, 0)):
        self.intensity = intensity
        self.color = color

    def apply(self, frame: PILImage.Image, time: float) -> PILImage.Image:
        w, h = frame.size
        Y, X = np.ogrid[:h, :w]
        cx, cy = w / 2, h / 2
        max_dist = math.sqrt(cx**2 + cy**2)
        dist = np.sqrt((X - cx)**2 + (Y - cy)**2) / max_dist
        falloff = np.clip(dist ** 1.5 * self.intensity * 2, 0, 1)

        arr = np.array(frame.convert("RGBA"), dtype=np.float32)
        for c in range(3):
            arr[:, :, c] = arr[:, :, c] * (1 - falloff) + self.color[c] * falloff
        return PILImage.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")


import math
