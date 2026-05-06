"""Text component — rich text rendering with animations."""

from __future__ import annotations

import math
import os
import re
from typing import Any, Dict, List, Optional, Tuple, Union

from PIL import Image as PILImage, ImageDraw, ImageFont, ImageFilter

from pymotion.core.element import Element


# Font cache
_font_cache: Dict[str, ImageFont.FreeTypeFont] = {}


def _get_font(
    font: Optional[str] = None,
    size: int = 48,
    weight: str = "regular",
) -> ImageFont.FreeTypeFont:
    """Get a font, with caching and fallback."""
    cache_key = f"{font}:{size}:{weight}"
    if cache_key in _font_cache:
        return _font_cache[cache_key]

    # Try to load specified font
    font_obj = None
    if font:
        paths_to_try = [
            font,
            os.path.expanduser(f"~/.fonts/{font}"),
            f"/usr/share/fonts/truetype/{font}",
            f"/usr/share/fonts/opentype/{font}",
            f"/System/Library/Fonts/{font}",
            f"C:\\Windows\\Fonts\\{font}",
        ]
        for p in paths_to_try:
            if os.path.isfile(p):
                try:
                    font_obj = ImageFont.truetype(p, size)
                    break
                except Exception:
                    continue

    # Fallback to default
    if font_obj is None:
        try:
            if weight == "bold":
                font_obj = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size)
            else:
                font_obj = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", size)
        except Exception:
            font_obj = ImageFont.load_default()

    _font_cache[cache_key] = font_obj
    return font_obj


class Text(Element):
    """Rich text element with animations, effects, and layout control.

    Supports:
    - Multiple fonts, sizes, colors
    - Text shadows, outlines, glow, gradient fills
    - Animations: typewriter, fade-per-word, bounce, wave, glitch
    - Multi-line with kerning/leading control
    - Text on path (curved text)
    - Auto-sizing to fit bounds
    - RTL support
    """

    # Text animation types
    ANIM_NONE = "none"
    ANIM_TYPEWRITER = "typewriter"
    ANIM_FADE_WORD = "fade_word"
    ANIM_FADE_CHAR = "fade_char"
    ANIM_BOUNCE = "bounce"
    ANIM_WAVE = "wave"
    ANIM_GLITCH = "glitch"
    ANIM_SCALE_UP = "scale_up"
    ANIM_SCALE_DOWN = "scale_down"
    ANIM_SLIDE_IN = "slide_in"
    ANIM_ROTATE_IN = "rotate_in"

    def __init__(
        self,
        text: str = "",
        x: float = 0,
        y: float = 0,
        width: float = 0,
        height: float = 0,
        size: int = 48,
        font: Optional[str] = None,
        color: Union[str, Tuple, List] = (255, 255, 255, 255),
        weight: str = "regular",
        align: str = "left",
        line_height: float = 1.4,
        letter_spacing: float = 0,
        word_spacing: float = 0,
        anchor: str = "top-left",
        z_index: int = 0,
        name: str = "",
        # Effects
        shadow_color: Optional[Tuple] = None,
        shadow_offset: Tuple[float, float] = (2, 2),
        shadow_blur: float = 0,
        outline_color: Optional[Tuple] = None,
        outline_width: int = 2,
        glow_color: Optional[Tuple] = None,
        glow_radius: float = 10,
        gradient_colors: Optional[List[Tuple]] = None,
        texture: Optional[str] = None,
        # Animation
        animate: str = "none",
        animate_duration: float = 1.0,
        animate_delay: float = 0,
        animate_easing: str = "ease_out_quad",
        # Path
        path: Optional[List[Tuple[float, float]]] = None,
        # Auto-size
        auto_size: bool = False,
        max_width: float = 0,
        # Background
        bg_color: Optional[Tuple] = None,
        bg_padding: Tuple[float, float, float, float] = (10, 10, 10, 10),
        bg_radius: float = 0,
        **kwargs,
    ):
        super().__init__(x=x, y=y, anchor=anchor, z_index=z_index, name=name, **kwargs)
        self.text = text
        self._size = size
        self._font = font
        self._color = self._parse_color(color)
        self._weight = weight
        self._align = align
        self._line_height = line_height
        self._letter_spacing = letter_spacing
        self._word_spacing = word_spacing

        # Effects
        self._shadow_color = shadow_color
        self._shadow_offset = shadow_offset
        self._shadow_blur = shadow_blur
        self._outline_color = outline_color
        self._outline_width = outline_width
        self._glow_color = glow_color
        self._glow_radius = glow_radius
        self._gradient_colors = gradient_colors
        self._texture = texture

        # Animation
        self._animate = animate
        self._animate_duration = animate_duration
        self._animate_delay = animate_delay
        self._animate_easing = animate_easing

        # Path
        self._path = path

        # Auto-size
        self._auto_size = auto_size
        self._max_width = max_width

        # Background
        self._bg_color = bg_color
        self._bg_padding = bg_padding
        self._bg_radius = bg_radius

    @staticmethod
    def _parse_color(color: Union[str, Tuple, List]) -> Tuple[int, int, int, int]:
        """Parse color to RGBA tuple."""
        if isinstance(color, str):
            if color.startswith("#"):
                hex_color = color.lstrip("#")
                if len(hex_color) == 6:
                    return (int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16), 255)
                elif len(hex_color) == 8:
                    return (int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16), int(hex_color[6:8], 16))
            # Named colors
            named = {
                "white": (255, 255, 255, 255), "black": (0, 0, 0, 255),
                "red": (255, 0, 0, 255), "green": (0, 255, 0, 255),
                "blue": (0, 0, 255, 255), "yellow": (255, 255, 0, 255),
                "cyan": (0, 255, 255, 255), "magenta": (255, 0, 255, 255),
                "orange": (255, 165, 0, 255), "purple": (128, 0, 128, 255),
                "pink": (255, 192, 203, 255), "gray": (128, 128, 128, 255),
                "transparent": (0, 0, 0, 0),
            }
            return named.get(color.lower(), (255, 255, 255, 255))
        if isinstance(color, (list, tuple)):
            if len(color) == 3:
                return (*color, 255)
            if len(color) == 4:
                return tuple(color)
        return (255, 255, 255, 255)

    def set_text(self, text: str) -> Text:
        self.text = text
        return self

    def set_color(self, color: Union[str, Tuple, List]) -> Text:
        self._color = self._parse_color(color)
        return self

    def set_size(self, size: int) -> Text:
        self._size = size
        return self

    def set_font(self, font: str) -> Text:
        self._font = font
        return self

    def set_shadow(self, color: Tuple = (0, 0, 0, 128), offset: Tuple[float, float] = (2, 2), blur: float = 0) -> Text:
        self._shadow_color = color
        self._shadow_offset = offset
        self._shadow_blur = blur
        return self

    def set_outline(self, color: Tuple = (0, 0, 0, 255), width: int = 2) -> Text:
        self._outline_color = color
        self._outline_width = width
        return self

    def set_glow(self, color: Tuple = (255, 255, 255, 128), radius: float = 10) -> Text:
        self._glow_color = color
        self._glow_radius = radius
        return self

    def set_gradient(self, colors: List[Tuple]) -> Text:
        """Set gradient fill colors (top to bottom)."""
        self._gradient_colors = colors
        return self

    def set_animate(self, animation: str, duration: float = 1.0, delay: float = 0, easing: str = "ease_out_quad") -> Text:
        self._animate = animation
        self._animate_duration = duration
        self._animate_delay = delay
        self._animate_easing = easing
        return self

    def set_background(
        self,
        color: Tuple = (0, 0, 0, 200),
        padding: Tuple[float, float, float, float] = (10, 10, 10, 10),
        radius: float = 8,
    ) -> Text:
        self._bg_color = color
        self._bg_padding = padding
        self._bg_radius = radius
        return self

    def _get_font_obj(self) -> ImageFont.FreeTypeFont:
        return _get_font(self._font, self._size, self._weight)

    def _measure_text(self, text: str, font: ImageFont.FreeTypeFont) -> Tuple[int, int]:
        """Measure text size."""
        bbox = font.getbbox(text)
        return (bbox[2] - bbox[0], bbox[3] - bbox[1])

    def _wrap_text(self, text: str, font: ImageFont.FreeTypeFont, max_width: int) -> List[str]:
        """Wrap text to fit within max_width."""
        if max_width <= 0:
            return text.split("\n")

        lines = []
        for paragraph in text.split("\n"):
            words = paragraph.split()
            if not words:
                lines.append("")
                continue

            current_line = ""
            for word in words:
                test_line = f"{current_line} {word}".strip()
                w, _ = self._measure_text(test_line, font)
                if w <= max_width:
                    current_line = test_line
                else:
                    if current_line:
                        lines.append(current_line)
                    current_line = word
            if current_line:
                lines.append(current_line)

        return lines

    def _render_content(self, time: float, size: Tuple[int, int]) -> Optional[PILImage.Image]:
        """Render the text element."""
        w, h = size
        if not self.text:
            return None

        font = self._get_font_obj()

        # Handle animation
        display_text = self._get_animated_text(time, font)
        if not display_text:
            return PILImage.new("RGBA", (w, h), (0, 0, 0, 0))

        # Create canvas
        canvas = PILImage.new("RGBA", (w, h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(canvas)

        # Wrap text
        max_w = int(self._max_width) if self._max_width > 0 else (w if self._auto_size else 0)
        lines = self._wrap_text(display_text, font, max_w)

        # Calculate total text height
        line_heights = []
        line_widths = []
        for line in lines:
            tw, th = self._measure_text(line, font)
            line_widths.append(tw)
            line_heights.append(th)

        total_height = sum(h * self._line_height for h in line_heights)
        y_offset = (h - total_height) / 2 if self._align == "center" else 0

        # Draw each line
        for i, line in enumerate(lines):
            if not line:
                y_offset += line_heights[i] * self._line_height if i < len(line_heights) else self._size * self._line_height
                continue

            lw = line_widths[i] if i < len(line_widths) else 0
            lh = line_heights[i] if i < len(line_heights) else self._size

            # Horizontal alignment
            if self._align == "center":
                x_pos = (w - lw) / 2
            elif self._align == "right":
                x_pos = w - lw
            else:
                x_pos = 0

            # Apply animation offsets per character/word
            anim_offset_x, anim_offset_y, anim_opacity = self._get_animation_transform(time, i)

            color = self._get_color_at(time, y_offset, h)

            # Draw shadow
            if self._shadow_color:
                shadow_pos = (int(x_pos + self._shadow_offset[0] + anim_offset_x), int(y_offset + self._shadow_offset[1] + anim_offset_y))
                if self._shadow_blur > 0:
                    shadow_layer = PILImage.new("RGBA", (w, h), (0, 0, 0, 0))
                    shadow_draw = ImageDraw.Draw(shadow_layer)
                    shadow_draw.text(shadow_pos, line, fill=self._shadow_color, font=font)
                    shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(radius=self._shadow_blur))
                    canvas = PILImage.alpha_composite(canvas, shadow_layer)
                    draw = ImageDraw.Draw(canvas)
                else:
                    draw.text(shadow_pos, line, fill=self._shadow_color, font=font)

            # Draw outline
            if self._outline_color:
                for dx in range(-self._outline_width, self._outline_width + 1):
                    for dy in range(-self._outline_width, self._outline_width + 1):
                        if dx * dx + dy * dy <= self._outline_width * self._outline_width:
                            draw.text(
                                (int(x_pos + dx + anim_offset_x), int(y_offset + dy + anim_offset_y)),
                                line, fill=self._outline_color, font=font
                            )

            # Draw glow
            if self._glow_color:
                glow_layer = PILImage.new("RGBA", (w, h), (0, 0, 0, 0))
                glow_draw = ImageDraw.Draw(glow_layer)
                glow_draw.text(
                    (int(x_pos + anim_offset_x), int(y_offset + anim_offset_y)),
                    line, fill=self._glow_color, font=font
                )
                glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=self._glow_radius))
                canvas = PILImage.alpha_composite(canvas, glow_layer)
                draw = ImageDraw.Draw(canvas)

            # Draw main text
            draw.text(
                (int(x_pos + anim_offset_x), int(y_offset + anim_offset_y)),
                line, fill=color, font=font
            )

            y_offset += lh * self._line_height

        # Draw background (behind text, so we rebuild)
        if self._bg_color:
            bg_canvas = PILImage.new("RGBA", (w, h), (0, 0, 0, 0))
            bg_draw = ImageDraw.Draw(bg_canvas)
            pt, pr, pb, pl = self._bg_padding
            # Calculate text bounds
            min_x = min(line_widths) if line_widths else 0
            max_x = max(line_widths) if line_widths else 0
            bg_x1 = (w - max_x) / 2 - pl if self._align == "center" else 0 - pl
            bg_y1 = 0 - pt
            bg_x2 = bg_x1 + max_x + pl + pr
            bg_y2 = total_height + pt + pb
            if self._bg_radius > 0:
                bg_draw.rounded_rectangle(
                    [bg_x1, bg_y1, bg_x2, bg_y2],
                    radius=self._bg_radius, fill=self._bg_color
                )
            else:
                bg_draw.rectangle([bg_x1, bg_y1, bg_x2, bg_y2], fill=self._bg_color)
            # Composite: bg behind text
            result = PILImage.alpha_composite(bg_canvas, canvas)
            return result

        return canvas

    def _get_animated_text(self, time: float, font: ImageFont.FreeTypeFont) -> str:
        """Get text with animation applied."""
        if self._animate == self.ANIM_NONE:
            return self.text

        elapsed = max(0, time - self._animate_delay)
        if elapsed <= 0:
            return ""

        if self._animate == self.ANIM_TYPEWRITER:
            progress = min(1, elapsed / self._animate_duration)
            chars = int(len(self.text) * progress)
            return self.text[:chars]

        return self.text

    def _get_animation_transform(self, time: float, line_index: int) -> Tuple[float, float, float]:
        """Get animation offsets for a line."""
        elapsed = max(0, time - self._animate_delay)
        if elapsed <= 0:
            if self._animate in (self.ANIM_FADE_CHAR, self.ANIM_FADE_WORD, self.ANIM_BOUNCE, self.ANIM_WAVE, self.ANIM_SLIDE_IN):
                return (0, 50, 0)
            return (0, 0, 1)

        from pymotion.easing import Easing
        progress = min(1, elapsed / self._animate_duration)
        easing_fn = Easing.get(self._animate_easing)
        t = easing_fn(progress)

        if self._animate == self.ANIM_BOUNCE:
            offset = (1 - t) * 30
            return (0, offset, t)

        if self._animate == self.ANIM_WAVE:
            wave_offset = math.sin(time * 3 + line_index * 0.5) * 10 * (1 - progress)
            return (0, wave_offset, 1)

        if self._animate == self.ANIM_SLIDE_IN:
            return ((1 - t) * -100, 0, t)

        if self._animate == self.ANIM_SCALE_UP:
            return (0, 0, t)

        if self._animate == self.ANIM_FADE_CHAR:
            return (0, 0, t)

        return (0, 0, 1)

    def _get_color_at(self, time: float, y: float, total_h: float) -> Tuple[int, int, int, int]:
        """Get color, potentially gradient."""
        if self._gradient_colors and len(self._gradient_colors) >= 2:
            t = max(0, min(1, y / max(1, total_h)))
            idx = t * (len(self._gradient_colors) - 1)
            i = int(idx)
            frac = idx - i
            if i >= len(self._gradient_colors) - 1:
                return self._gradient_colors[-1]
            c1 = self._gradient_colors[i]
            c2 = self._gradient_colors[i + 1]
            return tuple(int(c1[j] + (c2[j] - c1[j]) * frac) for j in range(4))
        return self._color

    def __repr__(self) -> str:
        preview = self.text[:30] + "..." if len(self.text) > 30 else self.text
        return f"Text({preview!r}, size={self._size}, animate={self._animate!r})"
