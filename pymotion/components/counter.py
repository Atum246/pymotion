"""Counter — animated number counting component."""

from __future__ import annotations

import math
from typing import Optional, Tuple, Union

from PIL import Image as PILImage, ImageDraw

from pymotion.core.element import Element
from pymotion.components.text import _get_font


class Counter(Element):
    """Animated counter — numbers counting up/down with formatting."""

    def __init__(
        self,
        from_value: float = 0,
        to_value: float = 100,
        duration: float = 2.0,
        x: float = 960,
        y: float = 540,
        font_size: int = 96,
        color: Tuple = (255, 255, 255, 255),
        prefix: str = "",
        suffix: str = "",
        decimals: int = 0,
        separator: str = ",",
        easing: str = "ease_out_cubic",
        anchor: str = "center",
        z_index: int = 0,
        name: str = "",
        **kwargs,
    ):
        super().__init__(x=x, y=y, anchor=anchor, z_index=z_index, name=name, **kwargs)
        self._from_value = from_value
        self._to_value = to_value
        self._duration = duration
        self._font_size = font_size
        self._color = color
        self._prefix = prefix
        self._suffix = suffix
        self._decimals = decimals
        self._separator = separator
        self._easing = easing

    def set_value(self, to_value: float) -> Counter:
        self._from_value = self._to_value
        self._to_value = to_value
        return self

    def _render_content(self, time: float, size: Tuple[int, int]) -> Optional[PILImage.Image]:
        w, h = size
        from pymotion.easing import Easing
        progress = min(1.0, time / self._duration) if self._duration > 0 else 1.0
        t = Easing.get(self._easing)(progress)
        value = self._from_value + (self._to_value - self._from_value) * t

        # Format number
        if self._decimals > 0:
            formatted = f"{value:,.{self._decimals}f}"
        else:
            formatted = f"{int(value):,}"
        if self._separator != ",":
            formatted = formatted.replace(",", self._separator)

        text = f"{self._prefix}{formatted}{self._suffix}"

        canvas = PILImage.new("RGBA", (w, h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(canvas)
        font = _get_font(size=self._font_size, weight="bold")
        bbox = font.getbbox(text)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        draw.text(((w - tw) // 2, (h - th) // 2), text, fill=self._color, font=font)
        return canvas

    def __repr__(self) -> str:
        return f"Counter({self._from_value} → {self._to_value})"
