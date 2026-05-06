"""Base chart class for all chart types."""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple, Union

from PIL import Image as PILImage, ImageDraw, ImageFont

from pymotion.core.element import Element
from pymotion.components.text import _get_font


class BaseChart(Element):
    """Base class for all chart components.

    Provides common functionality: data handling, axes, legends, labels, animation.
    """

    def __init__(
        self,
        data: Any = None,
        x: float = 0,
        y: float = 0,
        width: float = 600,
        height: float = 400,
        title: str = "",
        x_label: str = "",
        y_label: str = "",
        colors: Optional[List[Tuple]] = None,
        bg_color: Tuple = (30, 30, 30, 255),
        grid_color: Tuple = (60, 60, 60, 200),
        text_color: Tuple = (200, 200, 200, 255),
        title_color: Tuple = (255, 255, 255, 255),
        show_grid: bool = True,
        show_legend: bool = True,
        show_values: bool = False,
        animate: bool = True,
        animate_duration: float = 1.5,
        animate_easing: str = "ease_out_cubic",
        corner_radius: float = 12,
        padding: Tuple[float, float, float, float] = (50, 30, 50, 60),
        font_size: int = 16,
        title_size: int = 20,
        anchor: str = "top-left",
        z_index: int = 0,
        name: str = "",
        **kwargs,
    ):
        super().__init__(x=x, y=y, width=width, height=height, anchor=anchor, z_index=z_index, name=name, **kwargs)
        self._data = data or {}
        self._title = title
        self._x_label = x_label
        self._y_label = y_label
        self._colors = colors or [
            (66, 133, 244, 255), (234, 67, 53, 255), (251, 188, 4, 255),
            (52, 168, 83, 255), (171, 71, 188, 255), (255, 112, 67, 255),
            (38, 198, 218, 255), (255, 167, 38, 255),
        ]
        self._bg_color = bg_color
        self._grid_color = grid_color
        self._text_color = text_color
        self._title_color = title_color
        self._show_grid = show_grid
        self._show_legend = show_legend
        self._show_values = show_values
        self._animate = animate
        self._animate_duration = animate_duration
        self._animate_easing = animate_easing
        self._corner_radius = corner_radius
        self._padding = padding  # top, right, bottom, left
        self._font_size = font_size
        self._title_size = title_size

    def set_data(self, data: Any) -> BaseChart:
        self._data = data
        return self

    def _get_animation_progress(self, time: float) -> float:
        if not self._animate:
            return 1.0
        from pymotion.easing import Easing
        progress = min(1.0, time / self._animate_duration) if self._animate_duration > 0 else 1.0
        return Easing.get(self._animate_easing)(progress)

    def _draw_background(self, draw: ImageDraw.Draw, w: int, h: int):
        """Draw chart background with rounded corners."""
        cr = self._corner_radius
        if cr > 0:
            draw.rounded_rectangle([0, 0, w - 1, h - 1], radius=cr, fill=self._bg_color)
        else:
            draw.rectangle([0, 0, w - 1, h - 1], fill=self._bg_color)

    def _draw_title(self, draw: ImageDraw.Draw, w: int):
        """Draw chart title."""
        if self._title:
            font = _get_font(size=self._title_size, weight="bold")
            bbox = font.getbbox(self._title)
            tw = bbox[2] - bbox[0]
            draw.text(((w - tw) // 2, self._padding[0] // 2 - self._title_size // 2),
                      self._title, fill=self._title_color, font=font)

    def _draw_grid(self, draw: ImageDraw.Draw, chart_x: int, chart_y: int, chart_w: int, chart_h: int, y_steps: int = 5, x_steps: int = 5):
        """Draw grid lines."""
        if not self._show_grid:
            return
        # Horizontal
        for i in range(y_steps + 1):
            y = chart_y + int(chart_h * i / y_steps)
            draw.line([(chart_x, y), (chart_x + chart_w, y)], fill=self._grid_color, width=1)
        # Vertical
        for i in range(x_steps + 1):
            x = chart_x + int(chart_w * i / x_steps)
            draw.line([(x, chart_y), (x, chart_y + chart_h)], fill=self._grid_color, width=1)

    def _draw_axes(self, draw: ImageDraw.Draw, chart_x: int, chart_y: int, chart_w: int, chart_h: int):
        """Draw axes labels."""
        font = _get_font(size=self._font_size)
        if self._x_label:
            bbox = font.getbbox(self._x_label)
            tw = bbox[2] - bbox[0]
            draw.text((chart_x + (chart_w - tw) // 2, chart_y + chart_h + 10),
                      self._x_label, fill=self._text_color, font=font)
        if self._y_label:
            # Draw vertically (simplified: just draw horizontally)
            draw.text((5, chart_y + chart_h // 2), self._y_label, fill=self._text_color, font=font)

    def _render_content(self, time: float, size: Tuple[int, int]) -> Optional[PILImage.Image]:
        """Override in subclasses."""
        return PILImage.new("RGBA", size, self._bg_color)
