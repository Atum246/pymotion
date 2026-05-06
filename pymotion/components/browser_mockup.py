"""Browser mockup component — Chrome/Safari frame."""

from __future__ import annotations

from typing import Optional, Tuple

from PIL import Image as PILImage, ImageDraw

from pymotion.core.element import Element


class BrowserMockup(Element):
    """Browser mockup — display content inside a browser frame."""

    def __init__(
        self,
        content: Optional[Element] = None,
        url: str = "https://example.com",
        x: float = 0,
        y: float = 0,
        width: float = 1200,
        height: float = 800,
        style: str = "chrome",
        anchor: str = "top-left",
        z_index: int = 0,
        name: str = "",
        **kwargs,
    ):
        super().__init__(x=x, y=y, width=width, height=height, anchor=anchor, z_index=z_index, name=name, **kwargs)
        self._content = content
        self._url = url
        self._style = style

    def set_content(self, content: Element) -> BrowserMockup:
        self._content = content
        return self

    def _render_content(self, time: float, size: Tuple[int, int]) -> Optional[PILImage.Image]:
        w, h = size
        canvas = PILImage.new("RGBA", (w, h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(canvas)

        bar_h = 45
        tab_h = 35

        # Window frame
        draw.rounded_rectangle([0, 0, w - 1, h - 1], radius=10, fill=(50, 50, 50))

        # Tab bar
        draw.rectangle([0, 0, w - 1, tab_h], fill=(60, 60, 60))
        draw.rounded_rectangle([0, 0, w - 1, tab_h], radius=10, fill=(60, 60, 60))
        draw.rectangle([0, tab_h - 10, w - 1, tab_h], fill=(60, 60, 60))

        # Tab
        tab_w = 200
        draw.rounded_rectangle([10, 5, 10 + tab_w, tab_h], radius=8, fill=(40, 40, 40))
        from pymotion.components.text import _get_font
        tab_font = _get_font(size=13)
        draw.text((25, 10), "Example", fill=(200, 200, 200), font=tab_font)

        # Close tab button
        draw.text((10 + tab_w - 25, 10), "×", fill=(150, 150, 150), font=tab_font)

        # Navigation bar
        draw.rectangle([0, tab_h, w - 1, tab_h + bar_h], fill=(50, 50, 50))

        # Nav buttons
        btn_y = tab_h + 10
        for i, symbol in enumerate(["←", "→", "↻"]):
            draw.text((15 + i * 30, btn_y), symbol, fill=(180, 180, 180), font=tab_font)

        # URL bar
        url_x = 110
        url_w = w - 200
        url_y = tab_h + 8
        url_h = bar_h - 16
        draw.rounded_rectangle([url_x, url_y, url_x + url_w, url_y + url_h], radius=url_h // 2, fill=(30, 30, 30))
        # Lock icon
        draw.text((url_x + 12, url_y + 3), "🔒", fill=(100, 200, 100), font=_get_font(size=14))
        url_font = _get_font(size=14)
        draw.text((url_x + 35, url_y + 5), self._url, fill=(200, 200, 200), font=url_font)

        # Content area
        content_y = tab_h + bar_h
        content_h = h - content_y
        draw.rectangle([0, content_y, w - 1, h - 1], fill=(30, 30, 30))

        if self._content:
            self._content.width.set(w)
            self._content.height.set(content_h)
            content_frame = self._content.render(time)
            if content_frame:
                canvas.paste(content_frame, (0, content_y), content_frame if content_frame.mode == "RGBA" else None)

        return canvas

    def __repr__(self) -> str:
        return f"BrowserMockup(url={self._url!r})"
