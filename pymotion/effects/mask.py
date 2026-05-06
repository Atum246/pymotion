"""Mask effects — shape masks, gradient masks, alpha masks."""

from __future__ import annotations

import math
from typing import Tuple, Optional

import numpy as np
from PIL import Image as PILImage, ImageDraw


class Mask:
    """Base mask effect."""
    def apply(self, frame: PILImage.Image, time: float) -> PILImage.Image:
        return frame


class ShapeMask(Mask):
    """Mask to a shape — circle, ellipse, rect, rounded rect."""

    def __init__(self, shape: str = "circle", feather: float = 0):
        self.shape = shape
        self.feather = feather

    def apply(self, frame, time):
        w, h = frame.size
        mask = PILImage.new("L", (w, h), 0)
        draw = ImageDraw.Draw(mask)

        if self.shape == "circle":
            r = min(w, h) // 2
            draw.ellipse([w // 2 - r, h // 2 - r, w // 2 + r, h // 2 + r], fill=255)
        elif self.shape == "rect":
            draw.rectangle([0, 0, w - 1, h - 1], fill=255)
        elif self.shape == "rounded_rect":
            draw.rounded_rectangle([0, 0, w - 1, h - 1], radius=min(w, h) // 8, fill=255)
        elif self.shape == "ellipse":
            draw.ellipse([0, 0, w - 1, h - 1], fill=255)
        elif self.shape == "triangle":
            draw.polygon([(w // 2, 0), (0, h), (w, h)], fill=255)
        elif self.shape == "star":
            points = []
            cx, cy = w // 2, h // 2
            r = min(w, h) // 2
            for i in range(10):
                angle = math.pi * i / 5 - math.pi / 2
                rad = r if i % 2 == 0 else r * 0.4
                points.append((cx + rad * math.cos(angle), cy + rad * math.sin(angle)))
            draw.polygon(points, fill=255)

        if self.feather > 0:
            mask = mask.filter(ImageFilter.GaussianBlur(radius=self.feather))

        result = frame.convert("RGBA")
        result.putalpha(mask)
        return result


class GradientMask(Mask):
    """Gradient-based mask — fade from visible to invisible."""

    def __init__(self, direction: str = "vertical", invert: bool = False):
        self.direction = direction
        self.invert = invert

    def apply(self, frame, time):
        w, h = frame.size
        mask = PILImage.new("L", (w, h), 0)
        arr = np.zeros((h, w), dtype=np.uint8)

        for y in range(h):
            for x in range(w):
                if self.direction == "vertical":
                    t = y / max(1, h - 1)
                elif self.direction == "horizontal":
                    t = x / max(1, w - 1)
                elif self.direction == "radial":
                    cx, cy = w / 2, h / 2
                    max_dist = math.sqrt(cx**2 + cy**2)
                    t = math.sqrt((x - cx)**2 + (y - cy)**2) / max_dist
                elif self.direction == "diagonal":
                    t = (x + y) / max(1, w + h - 2)
                else:
                    t = y / max(1, h - 1)

                if self.invert:
                    t = 1 - t
                arr[y, x] = int(t * 255)

        mask = PILImage.fromarray(arr, "L")
        result = frame.convert("RGBA")
        result.putalpha(mask)
        return result


class AlphaMask(Mask):
    """Use an external image as an alpha mask."""

    def __init__(self, mask_image: str, invert: bool = False):
        self.mask_path = mask_image
        self.invert = invert
        self._mask: Optional[PILImage.Image] = None

    def apply(self, frame, time):
        if self._mask is None:
            self._mask = PILImage.open(self.mask_path).convert("L")
            if self.invert:
                from PIL import ImageOps
                self._mask = ImageOps.invert(self._mask)

        mask = self._mask.resize(frame.size, PILImage.LANCZOS)
        result = frame.convert("RGBA")
        result.putalpha(mask)
        return result
