"""Border effects."""

from __future__ import annotations

from typing import Tuple, Optional, List
from PIL import Image as PILImage, ImageDraw


class Border:
    """Simple border around an element."""

    def __init__(self, color: Tuple = (255, 255, 255, 255), width: int = 3):
        self.color = color
        self.width = width

    def apply(self, frame: PILImage.Image, time: float) -> PILImage.Image:
        w, h = frame.size
        draw = ImageDraw.Draw(frame)
        for i in range(self.width):
            draw.rectangle([i, i, w - 1 - i, h - 1 - i], outline=self.color)
        return frame


class RoundedBorder:
    """Rounded border."""

    def __init__(self, color: Tuple = (255, 255, 255, 255), width: int = 3, radius: float = 12):
        self.color = color
        self.width = width
        self.radius = radius

    def apply(self, frame: PILImage.Image, time: float) -> PILImage.Image:
        w, h = frame.size
        draw = ImageDraw.Draw(frame)
        draw.rounded_rectangle([0, 0, w - 1, h - 1], radius=self.radius,
                                outline=self.color, width=self.width)
        return frame
