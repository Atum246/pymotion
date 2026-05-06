"""Phone mockup component — iPhone/Android frame."""

from __future__ import annotations

from typing import Optional, Tuple

from PIL import Image as PILImage, ImageDraw

from pymotion.core.element import Element


class PhoneMockup(Element):
    """Phone mockup — display content inside a phone frame."""

    def __init__(
        self,
        content: Optional[Element] = None,
        x: float = 0,
        y: float = 0,
        width: float = 375,
        height: float = 812,
        model: str = "iphone",
        color: Tuple = (40, 40, 40, 255),
        show_status_bar: bool = True,
        anchor: str = "top-left",
        z_index: int = 0,
        name: str = "",
        **kwargs,
    ):
        super().__init__(x=x, y=y, width=width, height=height, anchor=anchor, z_index=z_index, name=name, **kwargs)
        self._content = content
        self._model = model
        self._color = color
        self._show_status_bar = show_status_bar

    def set_content(self, content: Element) -> PhoneMockup:
        self._content = content
        return self

    def _render_content(self, time: float, size: Tuple[int, int]) -> Optional[PILImage.Image]:
        w, h = size
        canvas = PILImage.new("RGBA", (w, h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(canvas)

        border = 12
        corner_r = 40
        notch_w = 120
        notch_h = 30

        # Phone body
        draw.rounded_rectangle([0, 0, w - 1, h - 1], radius=corner_r, fill=self._color)

        # Screen area
        screen_x = border
        screen_y = border + notch_h + 10
        screen_w = w - border * 2
        screen_h = h - border * 2 - notch_h - 10
        draw.rectangle([screen_x, screen_y, screen_x + screen_w, screen_y + screen_h], fill=(20, 20, 20))

        # Render content
        if self._content:
            self._content.width.set(screen_w)
            self._content.height.set(screen_h)
            content_frame = self._content.render(time)
            if content_frame:
                canvas.paste(content_frame, (screen_x, screen_y), content_frame if content_frame.mode == "RGBA" else None)

        # Notch
        if self._model == "iphone":
            notch_x = (w - notch_w) // 2
            draw.rounded_rectangle([notch_x, 0, notch_x + notch_w, notch_h + 5],
                                   radius=15, fill=(0, 0, 0, 255))

        # Status bar
        if self._show_status_bar:
            from pymotion.components.text import _get_font
            font = _get_font(size=14)
            draw.text((screen_x + 10, screen_y + 5), "9:41", fill=(255, 255, 255), font=font)

        # Home indicator
        bar_w = 100
        bar_y = h - border - 8
        draw.rounded_rectangle([(w - bar_w) // 2, bar_y, (w + bar_w) // 2, bar_y + 4],
                               radius=2, fill=(255, 255, 255, 100))

        return canvas

    def __repr__(self) -> str:
        return f"PhoneMockup(model={self._model!r})"
