"""Progress bar component."""

from __future__ import annotations

import math
from typing import Optional, Tuple

from PIL import Image as PILImage, ImageDraw

from pymotion.core.element import Element
from pymotion.components.text import _get_font


class ProgressBar(Element):
    """Animated progress bar — linear, circular, or wave."""

    def __init__(
        self,
        value: float = 0.5,
        max_value: float = 1.0,
        x: float = 0,
        y: float = 0,
        width: float = 400,
        height: float = 30,
        style: str = "linear",
        color: Tuple = (0, 200, 255, 255),
        bg_color: Tuple = (50, 50, 50, 200),
        text_color: Tuple = (255, 255, 255, 255),
        show_text: bool = True,
        format_text: str = "{percent}%",
        corner_radius: float = 15,
        animate: bool = True,
        anchor: str = "top-left",
        z_index: int = 0,
        name: str = "",
        **kwargs,
    ):
        super().__init__(x=x, y=y, width=width, height=height, anchor=anchor, z_index=z_index, name=name, **kwargs)
        self._target_value = value
        self._max_value = max_value
        self._style = style
        self._color = color
        self._bg_color = bg_color
        self._text_color = text_color
        self._show_text = show_text
        self._format_text = format_text
        self._corner_radius = corner_radius
        self._animate = animate
        self._current_value = 0

    def set_value(self, value: float) -> ProgressBar:
        self._target_value = value
        return self

    def _render_content(self, time: float, size: Tuple[int, int]) -> Optional[PILImage.Image]:
        w, h = size

        # Animate value
        if self._animate:
            diff = self._target_value - self._current_value
            self._current_value += diff * 0.1
        else:
            self._current_value = self._target_value

        progress = min(1, max(0, self._current_value / self._max_value))
        canvas = PILImage.new("RGBA", (w, h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(canvas)

        if self._style == "circular":
            self._draw_circular(draw, progress, w, h)
        else:
            self._draw_linear(draw, progress, w, h)

        return canvas

    def _draw_linear(self, draw, progress, w, h):
        cr = self._corner_radius
        # Background
        draw.rounded_rectangle([0, 0, w - 1, h - 1], radius=cr, fill=self._bg_color)
        # Fill
        fill_w = max(0, int((w - 1) * progress))
        if fill_w > 0:
            draw.rounded_rectangle([0, 0, fill_w, h - 1], radius=cr, fill=self._color)
        # Text
        if self._show_text:
            pct = int(progress * 100)
            text = self._format_text.format(percent=pct, value=self._current_value, max=self._max_value)
            font = _get_font(size=max(12, h - 8), weight="bold")
            bbox = font.getbbox(text)
            tw = bbox[2] - bbox[0]
            th = bbox[3] - bbox[1]
            draw.text(((w - tw) // 2, (h - th) // 2), text, fill=self._text_color, font=font)

    def _draw_circular(self, draw, progress, w, h):
        cx, cy = w // 2, h // 2
        r = min(w, h) // 2 - 10
        # Background ring
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=self._bg_color, width=8)
        # Progress arc
        angle = progress * 360
        draw.arc([cx - r, cy - r, cx + r, cy + r], -90, -90 + angle, fill=self._color, width=8)
        # Text
        if self._show_text:
            pct = int(progress * 100)
            text = f"{pct}%"
            font = _get_font(size=max(12, r), weight="bold")
            bbox = font.getbbox(text)
            tw = bbox[2] - bbox[0]
            th = bbox[3] - bbox[1]
            draw.text((cx - tw // 2, cy - th // 2), text, fill=self._text_color, font=font)

    def __repr__(self) -> str:
        return f"ProgressBar(value={self._target_value}, style={self._style!r})"
