"""Chat bubble component — iMessage, WhatsApp, Discord style."""

from __future__ import annotations

from typing import Optional, Tuple

from PIL import Image as PILImage, ImageDraw

from pymotion.core.element import Element
from pymotion.components.text import _get_font, Text


class ChatBubble(Element):
    """Chat bubble — mimics messaging app styles."""

    STYLES = {
        "imessage": {"sent_bg": (0, 120, 255, 255), "recv_bg": (60, 60, 60, 255),
                     "text_color": (255, 255, 255, 255), "radius": 18},
        "whatsapp": {"sent_bg": (0, 90, 50, 255), "recv_bg": (50, 50, 50, 255),
                     "text_color": (255, 255, 255, 255), "radius": 12},
        "discord": {"sent_bg": (50, 50, 60, 255), "recv_bg": (50, 50, 60, 255),
                    "text_color": (220, 220, 220, 255), "radius": 8},
        "telegram": {"sent_bg": (70, 130, 180, 255), "recv_bg": (60, 60, 60, 255),
                     "text_color": (255, 255, 255, 255), "radius": 16},
        "slack": {"sent_bg": (60, 20, 120, 255), "recv_bg": (50, 50, 60, 255),
                  "text_color": (255, 255, 255, 255), "radius": 8},
    }

    def __init__(
        self,
        text: str = "Hello!",
        sender: str = "them",
        sender_name: str = "",
        style: str = "imessage",
        x: float = 0,
        y: float = 0,
        width: float = 400,
        font_size: int = 24,
        anchor: str = "top-left",
        z_index: int = 0,
        name: str = "",
        **kwargs,
    ):
        super().__init__(x=x, y=y, width=width, height=80, anchor=anchor, z_index=z_index, name=name, **kwargs)
        self._text = text
        self._sender = sender
        self._sender_name = sender_name
        self._style_config = self.STYLES.get(style, self.STYLES["imessage"])
        self._font_size = font_size

    def _render_content(self, time: float, size: Tuple[int, int]) -> Optional[PILImage.Image]:
        w, h = size
        cfg = self._style_config
        is_sent = self._sender == "me"

        canvas = PILImage.new("RGBA", (w, h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(canvas)

        bg = cfg["sent_bg"] if is_sent else cfg["recv_bg"]
        radius = cfg["radius"]

        # Calculate text size
        font = _get_font(size=self._font_size)
        lines = self._wrap_text(self._text, font, w - 40)
        line_h = self._font_size + 4
        text_h = len(lines) * line_h
        bubble_h = text_h + 20
        bubble_w = min(w - 20, max(80, max(len(l) for l in lines) * self._font_size // 2 + 40))

        # Position
        if is_sent:
            bx = w - bubble_w - 10
        else:
            bx = 10

        by = 10

        # Draw sender name
        if self._sender_name:
            name_font = _get_font(size=max(12, self._font_size - 6), weight="bold")
            name_color = (180, 180, 180, 255)
            draw.text((bx + 10, by), self._sender_name, fill=name_color, font=name_font)
            by += self._font_size

        # Draw bubble
        draw.rounded_rectangle([bx, by, bx + bubble_w, by + bubble_h], radius=radius, fill=bg)

        # Draw text
        ty = by + 10
        for line in lines:
            draw.text((bx + 15, ty), line, fill=cfg["text_color"], font=font)
            ty += line_h

        # Update element height
        self.height.set(by + bubble_h + 10)

        return canvas

    @staticmethod
    def _wrap_text(text, font, max_width):
        words = text.split()
        lines = []
        current = ""
        for word in words:
            test = f"{current} {word}".strip()
            bbox = font.getbbox(test)
            if bbox[2] - bbox[0] <= max_width:
                current = test
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
        return lines or [""]

    def __repr__(self) -> str:
        return f"ChatBubble({self._text!r}, sender={self._sender!r})"
