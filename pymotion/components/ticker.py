"""Ticker — scrolling news/info bar."""

from __future__ import annotations

from typing import List, Optional, Tuple

from PIL import Image as PILImage, ImageDraw

from pymotion.core.element import Element
from pymotion.components.text import _get_font


class Ticker(Element):
    """Scrolling ticker bar — news, info, breaking news."""

    def __init__(
        self,
        items: List[str] = None,
        x: float = 0,
        y: float = 0,
        width: float = 1920,
        height: float = 50,
        speed: float = 3,
        font_size: int = 24,
        text_color: Tuple = (255, 255, 255, 255),
        bg_color: Tuple = (200, 0, 0, 230),
        label: str = "",
        label_color: Tuple = (255, 255, 255, 255),
        label_bg: Tuple = (0, 0, 0, 255),
        anchor: str = "top-left",
        z_index: int = 0,
        name: str = "",
        **kwargs,
    ):
        super().__init__(x=x, y=y, width=width, height=height, anchor=anchor, z_index=z_index, name=name, **kwargs)
        self._items = items or ["Breaking News", "Latest updates coming soon"]
        self._speed = speed
        self._font_size = font_size
        self._text_color = text_color
        self._bg_color = bg_color
        self._label = label
        self._label_color = label_color
        self._label_bg = label_bg

    def _render_content(self, time: float, size: Tuple[int, int]) -> Optional[PILImage.Image]:
        w, h = size
        canvas = PILImage.new("RGBA", (w, h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(canvas)

        # Background
        draw.rectangle([0, 0, w - 1, h - 1], fill=self._bg_color)

        font = _get_font(size=self._font_size)
        full_text = "  •  ".join(self._items) + "  •  "
        text_w = font.getlength(full_text)

        # Label
        label_w = 0
        if self._label:
            label_font = _get_font(size=self._font_size, weight="bold")
            label_w = int(label_font.getlength(self._label)) + 20
            draw.rectangle([0, 0, label_w, h - 1], fill=self._label_bg)
            draw.text((10, (h - self._font_size) // 2), self._label, fill=self._label_color, font=label_font)

        # Scrolling text
        scroll_x = label_w + 10 - int(time * self._speed * 60) % int(text_w + w)
        draw.text((scroll_x, (h - self._font_size) // 2), full_text, fill=self._text_color, font=font)
        # Draw second copy for seamless loop
        draw.text((scroll_x + text_w + 20, (h - self._font_size) // 2), full_text, fill=self._text_color, font=font)

        return canvas

    def __repr__(self) -> str:
        return f"Ticker(items={len(self._items)})"
