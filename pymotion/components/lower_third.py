"""Lower third component — name tags, titles, subtitles."""

from __future__ import annotations

from typing import Optional, Tuple

from PIL import Image as PILImage, ImageDraw

from pymotion.core.element import Element
from pymotion.components.text import Text


class LowerThird(Element):
    """Lower third overlay — name tag with title and subtitle.

    Common in news broadcasts, interviews, presentations.
    """

    STYLES = {
        "modern": {"bg_color": (0, 0, 0, 200), "accent_color": (0, 150, 255, 255), "text_color": (255, 255, 255, 255)},
        "news": {"bg_color": (20, 60, 120, 230), "accent_color": (255, 200, 0, 255), "text_color": (255, 255, 255, 255)},
        "minimal": {"bg_color": (255, 255, 255, 200), "accent_color": (0, 0, 0, 255), "text_color": (0, 0, 0, 255)},
        "dark": {"bg_color": (30, 30, 30, 220), "accent_color": (255, 100, 50, 255), "text_color": (255, 255, 255, 255)},
        "gradient": {"bg_color": (0, 0, 0, 180), "accent_color": (100, 0, 255, 255), "text_color": (255, 255, 255, 255)},
    }

    def __init__(
        self,
        name: str = "John Doe",
        title: str = "Software Engineer",
        subtitle: str = "",
        x: float = 50,
        y: float = 800,
        width: float = 500,
        style: str = "modern",
        animate: str = "slide_in",
        duration: float = 3.0,
        anchor: str = "top-left",
        z_index: int = 0,
        **kwargs,
    ):
        super().__init__(x=x, y=y, width=width, height=120, anchor=anchor, z_index=z_index, **kwargs)
        self._name = name
        self._title = title
        self._subtitle = subtitle
        self._style = self.STYLES.get(style, self.STYLES["modern"])
        self._animate = animate
        self._duration = duration

    def _render_content(self, time: float, size: Tuple[int, int]) -> Optional[PILImage.Image]:
        w, h = size
        bg_color = self._style["bg_color"]
        accent = self._style["accent_color"]
        text_color = self._style["text_color"]

        canvas = PILImage.new("RGBA", (w, h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(canvas)

        # Animate
        offset_x = 0
        opacity = 1.0
        if self._animate == "slide_in":
            from pymotion.easing import Easing
            t = Easing.get("ease_out_cubic")(min(1, time / 0.5))
            offset_x = int((1 - t) * -w)
        elif self._animate == "fade_in":
            from pymotion.easing import Easing
            t = Easing.get("ease_out_quad")(min(1, time / 0.5))
            opacity = t

        # Background
        draw.rounded_rectangle([offset_x, 0, offset_x + w - 1, h - 1], radius=8, fill=bg_color)

        # Accent bar
        draw.rectangle([offset_x, 0, offset_x + 6, h - 1], fill=accent)

        # Text
        name_font_size = max(16, h // 3)
        title_font_size = max(12, h // 5)

        # Draw name
        from pymotion.components.text import _get_font
        name_font = _get_font(size=name_font_size, weight="bold")
        draw.text((offset_x + 20, 10), self._name, fill=text_color, font=name_font)

        # Draw title
        title_font = _get_font(size=title_font_size)
        draw.text((offset_x + 20, 10 + name_font_size + 5), self._title, fill=text_color, font=title_font)

        # Draw subtitle
        if self._subtitle:
            draw.text((offset_x + 20, 10 + name_font_size + title_font_size + 10),
                      self._subtitle, fill=(*text_color[:3], text_color[3] // 2), font=title_font)

        # Apply opacity
        if opacity < 1.0:
            r, g, b, a = canvas.split()
            a = a.point(lambda x: int(x * opacity))
            canvas.putalpha(a)

        return canvas

    def __repr__(self) -> str:
        return f"LowerThird({self._name!r}, {self._title!r})"
