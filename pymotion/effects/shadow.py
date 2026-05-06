"""Shadow effects — drop shadow, inner shadow."""

from __future__ import annotations

from typing import Tuple

from PIL import Image as PILImage, ImageFilter, ImageDraw


class DropShadow:
    """Drop shadow effect."""

    def __init__(self, color: Tuple = (0, 0, 0, 150), offset: Tuple[float, float] = (5, 5), blur: float = 10):
        self.color = color
        self.offset = offset
        self.blur = blur

    def apply(self, frame: PILImage.Image, time: float) -> PILImage.Image:
        w, h = frame.size
        # Create shadow from alpha channel
        if frame.mode != "RGBA":
            frame = frame.convert("RGBA")
        alpha = frame.split()[3]

        shadow = PILImage.new("RGBA", (w, h), (0, 0, 0, 0))
        shadow_arr = PILImage.new("L", (w, h), 0)
        shadow_arr.paste(alpha)

        # Create colored shadow
        shadow_color = PILImage.new("RGBA", (w, h), self.color)
        shadow.putalpha(shadow_arr)

        if self.blur > 0:
            shadow = shadow.filter(ImageFilter.GaussianBlur(radius=self.blur))

        # Offset
        result = PILImage.new("RGBA", (w + int(abs(self.offset[0])) + 10, h + int(abs(self.offset[1])) + 10), (0, 0, 0, 0))
        ox = max(0, int(self.offset[0]))
        oy = max(0, int(self.offset[1]))
        result.paste(shadow, (ox, oy))
        result.paste(frame, (0, 0), frame)

        # Crop back to original size
        result = result.crop((0, 0, w, h))
        return result


class InnerShadow:
    """Inner shadow effect."""

    def __init__(self, color: Tuple = (0, 0, 0, 100), offset: Tuple[float, float] = (3, 3), blur: float = 5):
        self.color = color
        self.offset = offset
        self.blur = blur

    def apply(self, frame: PILImage.Image, time: float) -> PILImage.Image:
        if frame.mode != "RGBA":
            frame = frame.convert("RGBA")
        w, h = frame.size
        alpha = frame.split()[3]

        # Invert alpha for inner shadow
        inner = alpha.point(lambda x: 255 - x)
        shadow = PILImage.new("RGBA", (w, h), self.color)
        shadow.putalpha(inner)
        if self.blur > 0:
            shadow = shadow.filter(ImageFilter.GaussianBlur(radius=self.blur))

        result = frame.copy()
        result = PILImage.alpha_composite(result, shadow)
        return result
