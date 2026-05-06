"""Background component — solid, gradient, and image backgrounds."""

from __future__ import annotations

import math
from typing import Optional, Tuple, Union, List

from PIL import Image as PILImage, ImageDraw

from pymotion.core.element import Element


class Background(Element):
    """Base background element."""

    def __init__(self, width: int = 1920, height: int = 1080, **kwargs):
        super().__init__(x=0, y=0, width=width, height=height, **kwargs)


class SolidBackground(Background):
    """Solid color background."""

    def __init__(self, color: Tuple = (0, 0, 0, 255), width: int = 1920, height: int = 1080, **kwargs):
        super().__init__(width=width, height=height, **kwargs)
        self._color = color if len(color) == 4 else (*color, 255)

    def _render_content(self, time, size):
        return PILImage.new("RGBA", size, self._color)


class GradientBackground(Background):
    """Gradient background — linear, radial, conic."""

    def __init__(
        self,
        colors: List[Tuple],
        direction: str = "vertical",
        width: int = 1920,
        height: int = 1080,
        **kwargs,
    ):
        super().__init__(width=width, height=height, **kwargs)
        self._colors = colors
        self._direction = direction

    def _render_content(self, time, size):
        w, h = size
        if w <= 0 or h <= 0:
            return None
        img = PILImage.new("RGBA", (w, h))
        pixels = img.load()
        colors = self._colors

        for y in range(h):
            for x in range(w):
                if self._direction == "vertical":
                    t = y / max(1, h - 1)
                elif self._direction == "horizontal":
                    t = x / max(1, w - 1)
                elif self._direction == "diagonal":
                    t = (x + y) / max(1, w + h - 2)
                elif self._direction == "radial":
                    cx, cy = w / 2, h / 2
                    max_dist = math.sqrt(cx**2 + cy**2)
                    dist = math.sqrt((x - cx)**2 + (y - cy)**2)
                    t = min(1, dist / max_dist)
                elif self._direction == "conic":
                    cx, cy = w / 2, h / 2
                    angle = math.atan2(y - cy, x - cx)
                    t = (angle + math.pi) / (2 * math.pi)
                else:
                    t = y / max(1, h - 1)

                idx = t * (len(colors) - 1)
                i = min(int(idx), len(colors) - 2)
                frac = idx - i
                c1 = colors[i]
                c2 = colors[i + 1]
                r = int(c1[0] + (c2[0] - c1[0]) * frac)
                g = int(c1[1] + (c2[1] - c1[1]) * frac)
                b = int(c1[2] + (c2[2] - c1[2]) * frac)
                a = int(c1[3] + (c2[3] - c1[3]) * frac) if len(c1) > 3 and len(c2) > 3 else 255
                pixels[x, y] = (max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b)), max(0, min(255, a)))

        return img


class ImageBackground(Background):
    """Image background with fit modes."""

    def __init__(self, source: str, width: int = 1920, height: int = 1080, fit: str = "cover", **kwargs):
        super().__init__(width=width, height=height, **kwargs)
        self._source = source
        self._fit = fit
        self._blur = 0
        self._brightness = 1.0

    def set_filter(self, blur: float = 0, brightness: float = 1.0) -> ImageBackground:
        self._blur = blur
        self._brightness = brightness
        return self

    def _render_content(self, time, size):
        from pymotion.components.image import Image
        img_elem = Image(self._source, width=size[0], height=size[1], fit=self._fit)
        frame = img_elem._render_content(time, size)
        if frame and self._blur > 0:
            from PIL import ImageFilter
            frame = frame.filter(ImageFilter.GaussianBlur(radius=self._blur))
        if frame and self._brightness != 1.0:
            from PIL import ImageEnhance
            frame = ImageEnhance.Brightness(frame).enhance(self._brightness)
        return frame
