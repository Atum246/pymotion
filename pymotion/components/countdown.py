"""Countdown timer component."""

from __future__ import annotations

import math
from typing import Optional, Tuple

from PIL import Image as PILImage, ImageDraw

from pymotion.core.element import Element
from pymotion.components.text import _get_font


class Countdown(Element):
    """Animated countdown timer — numbers, circular, or bar style."""

    STYLES = {"number", "circular", "bar", "flip"}

    def __init__(
        self,
        from_time: float = 10,
        to_time: float = 0,
        x: float = 960,
        y: float = 540,
        size: float = 200,
        style: str = "number",
        color: Tuple = (255, 255, 255, 255),
        bg_color: Tuple = (0, 0, 0, 128),
        accent_color: Tuple = (255, 80, 80, 255),
        font_size: int = 72,
        anchor: str = "center",
        z_index: int = 0,
        name: str = "",
        **kwargs,
    ):
        super().__init__(x=x, y=y, width=size, height=size, anchor=anchor, z_index=z_index, name=name, **kwargs)
        self._from_time = from_time
        self._to_time = to_time
        self._style = style
        self._color = color
        self._bg_color = bg_color
        self._accent_color = accent_color
        self._font_size = font_size

    def _render_content(self, time: float, size: Tuple[int, int]) -> Optional[PILImage.Image]:
        w, h = size
        elapsed = time
        remaining = max(self._to_time, self._from_time - elapsed)
        progress = 1 - (remaining - self._to_time) / max(0.001, self._from_time - self._to_time)

        canvas = PILImage.new("RGBA", (w, h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(canvas)

        if self._style == "number":
            self._draw_number(canvas, draw, remaining, w, h)
        elif self._style == "circular":
            self._draw_circular(canvas, draw, progress, remaining, w, h)
        elif self._style == "bar":
            self._draw_bar(canvas, draw, progress, remaining, w, h)
        elif self._style == "flip":
            self._draw_number(canvas, draw, remaining, w, h)

        return canvas

    def _draw_number(self, canvas, draw, remaining, w, h):
        secs = int(math.ceil(remaining))
        font = _get_font(size=self._font_size, weight="bold")

        # Pulse effect near zero
        scale = 1.0
        if remaining < 3:
            import math as m
            scale = 1.0 + 0.1 * m.sin(remaining * m.pi * 4)

        text = str(secs)
        bbox = font.getbbox(text)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        x = (w - tw) // 2
        y = (h - th) // 2

        # Background circle
        r = max(w, h) // 2
        draw.ellipse([w // 2 - r, h // 2 - r, w // 2 + r, h // 2 + r], fill=self._bg_color)

        draw.text((x, y), text, fill=self._color, font=font)

    def _draw_circular(self, canvas, draw, progress, remaining, w, h):
        cx, cy = w // 2, h // 2
        r = min(w, h) // 2 - 10

        # Background circle
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=self._bg_color, width=8)

        # Progress arc
        angle = progress * 360
        draw.arc([cx - r, cy - r, cx + r, cy + r], -90, -90 + angle, fill=self._accent_color, width=8)

        # Number
        secs = int(math.ceil(remaining))
        font = _get_font(size=self._font_size, weight="bold")
        text = str(secs)
        bbox = font.getbbox(text)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        draw.text((cx - tw // 2, cy - th // 2), text, fill=self._color, font=font)

    def _draw_bar(self, canvas, draw, progress, remaining, w, h):
        bar_h = 20
        y = h // 2 - bar_h // 2

        # Background bar
        draw.rounded_rectangle([10, y, w - 10, y + bar_h], radius=bar_h // 2, fill=self._bg_color)

        # Progress bar
        bar_w = int((w - 20) * progress)
        if bar_w > 0:
            draw.rounded_rectangle([10, y, 10 + bar_w, y + bar_h], radius=bar_h // 2, fill=self._accent_color)

        # Number
        secs = int(math.ceil(remaining))
        font = _get_font(size=self._font_size, weight="bold")
        text = str(secs)
        bbox = font.getbbox(text)
        tw = bbox[2] - bbox[0]
        draw.text(((w - tw) // 2, y - self._font_size - 10), text, fill=self._color, font=font)

    def __repr__(self) -> str:
        return f"Countdown(from={self._from_time}, style={self._style!r})"
