"""Shape components — rect, circle, polygon, star, arrow, line."""

from __future__ import annotations

import math
from typing import Any, List, Optional, Tuple, Union

from PIL import Image as PILImage, ImageDraw

from pymotion.core.element import Element


class Shape(Element):
    """Base shape element with fill, stroke, and gradient support."""

    def __init__(
        self,
        x: float = 0,
        y: float = 0,
        width: float = 100,
        height: float = 100,
        fill: Union[str, Tuple, List] = (255, 255, 255, 255),
        stroke: Optional[Union[str, Tuple]] = None,
        stroke_width: int = 2,
        stroke_dash: Optional[List[int]] = None,
        corner_radius: float = 0,
        anchor: str = "top-left",
        z_index: int = 0,
        name: str = "",
        **kwargs,
    ):
        super().__init__(x=x, y=y, width=width, height=height, anchor=anchor, z_index=z_index, name=name, **kwargs)
        self._fill = self._parse_color(fill)
        self._stroke = self._parse_color(stroke) if stroke else None
        self._stroke_width = stroke_width
        self._stroke_dash = stroke_dash
        self._corner_radius = corner_radius
        self._gradient: Optional[List[Tuple]] = None
        self._gradient_direction: str = "vertical"

    @staticmethod
    def _parse_color(color) -> Tuple[int, int, int, int]:
        if isinstance(color, str):
            if color.startswith("#"):
                h = color.lstrip("#")
                if len(h) == 6:
                    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)
                elif len(h) == 8:
                    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(h[6:8], 16))
            named = {"white": (255,255,255,255), "black": (0,0,0,255), "red": (255,0,0,255),
                     "green": (0,255,0,255), "blue": (0,0,255,255), "transparent": (0,0,0,0)}
            return named.get(color.lower(), (255, 255, 255, 255))
        if isinstance(color, (list, tuple)):
            if len(color) == 3: return (*color, 255)
            if len(color) == 4: return tuple(color)
        return (255, 255, 255, 255)

    def set_fill(self, color) -> Shape:
        self._fill = self._parse_color(color)
        return self

    def set_stroke(self, color, width: int = 2) -> Shape:
        self._stroke = self._parse_color(color)
        self._stroke_width = width
        return self

    def set_gradient(self, colors: List[Tuple], direction: str = "vertical") -> Shape:
        self._gradient = colors
        self._gradient_direction = direction
        return self

    def set_corner_radius(self, radius: float) -> Shape:
        self._corner_radius = radius
        return self

    def _create_gradient_fill(self, w: int, h: int) -> PILImage.Image:
        """Create a gradient fill image."""
        if not self._gradient or len(self._gradient) < 2:
            return None
        gradient = PILImage.new("RGBA", (w, h))
        for y in range(h):
            for x in range(w):
                if self._gradient_direction == "vertical":
                    t = y / max(1, h - 1)
                elif self._gradient_direction == "horizontal":
                    t = x / max(1, w - 1)
                elif self._gradient_direction == "diagonal":
                    t = (x + y) / max(1, w + h - 2)
                elif self._gradient_direction == "radial":
                    cx, cy = w / 2, h / 2
                    max_dist = math.sqrt(cx**2 + cy**2)
                    dist = math.sqrt((x - cx)**2 + (y - cy)**2)
                    t = min(1, dist / max_dist)
                else:
                    t = y / max(1, h - 1)

                idx = t * (len(self._gradient) - 1)
                i = min(int(idx), len(self._gradient) - 2)
                frac = idx - i
                c1 = self._gradient[i]
                c2 = self._gradient[i + 1]
                r = int(c1[0] + (c2[0] - c1[0]) * frac)
                g = int(c1[1] + (c2[1] - c1[1]) * frac)
                b = int(c1[2] + (c2[2] - c1[2]) * frac)
                a = int(c1[3] + (c2[3] - c1[3]) * frac) if len(c1) > 3 else 255
                gradient.putpixel((x, y), (r, g, b, a))
        return gradient

    def _render_content(self, time: float, size: Tuple[int, int]) -> Optional[PILImage.Image]:
        w, h = size
        if w <= 0 or h <= 0:
            return None
        canvas = PILImage.new("RGBA", (w, h), (0, 0, 0, 0))
        self._draw_shape(canvas, time, w, h)
        return canvas

    def _draw_shape(self, canvas: PILImage.Image, time: float, w: int, h: int):
        """Override in subclasses to draw specific shapes."""
        pass


class Rect(Shape):
    """Rectangle shape with optional rounded corners."""

    def _draw_shape(self, canvas, time, w, h):
        draw = ImageDraw.Draw(canvas)
        fill = self._fill

        # Create gradient if set
        if self._gradient:
            grad = self._create_gradient_fill(w, h)
            if grad:
                mask = PILImage.new("L", (w, h), 0)
                mask_draw = ImageDraw.Draw(mask)
                if self._corner_radius > 0:
                    mask_draw.rounded_rectangle([0, 0, w-1, h-1], radius=self._corner_radius, fill=255)
                else:
                    mask_draw.rectangle([0, 0, w-1, h-1], fill=255)
                canvas.paste(grad, mask=mask)
                fill = None

        if fill and fill[3] > 0:
            if self._corner_radius > 0:
                draw.rounded_rectangle([0, 0, w-1, h-1], radius=self._corner_radius, fill=fill)
            else:
                draw.rectangle([0, 0, w-1, h-1], fill=fill)

        if self._stroke and self._stroke[3] > 0:
            if self._stroke_dash:
                self._draw_dashed_rect(draw, 0, 0, w-1, h-1, self._stroke, self._stroke_width, self._stroke_dash)
            elif self._corner_radius > 0:
                draw.rounded_rectangle([0, 0, w-1, h-1], radius=self._corner_radius,
                                       outline=self._stroke, width=self._stroke_width)
            else:
                draw.rectangle([0, 0, w-1, h-1], outline=self._stroke, width=self._stroke_width)

    @staticmethod
    def _draw_dashed_rect(draw, x1, y1, x2, y2, color, width, dash_pattern):
        dash, gap = dash_pattern[0], dash_pattern[1] if len(dash_pattern) > 1 else dash_pattern[0]
        # Top
        for x in range(x1, x2, dash + gap):
            draw.line([(x, y1), (min(x + dash, x2), y1)], fill=color, width=width)
        # Bottom
        for x in range(x1, x2, dash + gap):
            draw.line([(x, y2), (min(x + dash, x2), y2)], fill=color, width=width)
        # Left
        for y in range(y1, y2, dash + gap):
            draw.line([(x1, y), (x1, min(y + dash, y2))], fill=color, width=width)
        # Right
        for y in range(y1, y2, dash + gap):
            draw.line([(x2, y), (x2, min(y + dash, y2))], fill=color, width=width)


class Circle(Shape):
    """Circle/ellipse shape."""

    def _draw_shape(self, canvas, time, w, h):
        draw = ImageDraw.Draw(canvas)
        fill = self._fill
        if self._gradient:
            grad = self._create_gradient_fill(w, h)
            if grad:
                mask = PILImage.new("L", (w, h), 0)
                mask_draw = ImageDraw.Draw(mask)
                mask_draw.ellipse([0, 0, w-1, h-1], fill=255)
                canvas.paste(grad, mask=mask)
                fill = None
        if fill and fill[3] > 0:
            draw.ellipse([0, 0, w-1, h-1], fill=fill)
        if self._stroke and self._stroke[3] > 0:
            draw.ellipse([0, 0, w-1, h-1], outline=self._stroke, width=self._stroke_width)


class Ellipse(Circle):
    """Ellipse — just a Circle with different width/height."""


class Polygon(Shape):
    """Regular polygon with N sides."""

    def __init__(self, *args, sides: int = 6, **kwargs):
        super().__init__(*args, **kwargs)
        self._sides = sides

    def _draw_shape(self, canvas, time, w, h):
        draw = ImageDraw.Draw(canvas)
        cx, cy = w / 2, h / 2
        r = min(w, h) / 2
        points = []
        for i in range(self._sides):
            angle = 2 * math.pi * i / self._sides - math.pi / 2
            points.append((cx + r * math.cos(angle), cy + r * math.sin(angle)))
        if self._fill[3] > 0:
            draw.polygon(points, fill=self._fill)
        if self._stroke and self._stroke[3] > 0:
            draw.polygon(points, outline=self._stroke, width=self._stroke_width)


class Star(Shape):
    """Star shape with configurable points."""

    def __init__(self, *args, points: int = 5, inner_radius: float = 0.4, **kwargs):
        super().__init__(*args, **kwargs)
        self._points = points
        self._inner_radius = inner_radius

    def _draw_shape(self, canvas, time, w, h):
        draw = ImageDraw.Draw(canvas)
        cx, cy = w / 2, h / 2
        outer_r = min(w, h) / 2
        inner_r = outer_r * self._inner_radius
        all_points = []
        for i in range(self._points * 2):
            angle = math.pi * i / self._points - math.pi / 2
            r = outer_r if i % 2 == 0 else inner_r
            all_points.append((cx + r * math.cos(angle), cy + r * math.sin(angle)))
        if self._fill[3] > 0:
            draw.polygon(all_points, fill=self._fill)
        if self._stroke and self._stroke[3] > 0:
            draw.polygon(all_points, outline=self._stroke, width=self._stroke_width)


class Arrow(Shape):
    """Arrow shape pointing in a direction."""

    def __init__(self, *args, direction: str = "right", head_size: float = 0.4, **kwargs):
        super().__init__(*args, **kwargs)
        self._direction = direction
        self._head_size = head_size

    def _draw_shape(self, canvas, time, w, h):
        draw = ImageDraw.Draw(canvas)
        hs = self._head_size

        if self._direction == "right":
            points = [(0, h*0.3), (w*(1-hs), h*0.3), (w*(1-hs), 0), (w, h/2),
                      (w*(1-hs), h), (w*(1-hs), h*0.7), (0, h*0.7)]
        elif self._direction == "left":
            points = [(w, h*0.3), (w*hs, h*0.3), (w*hs, 0), (0, h/2),
                      (w*hs, h), (w*hs, h*0.7), (w, h*0.7)]
        elif self._direction == "down":
            points = [(w*0.3, 0), (w*0.3, h*(1-hs)), (0, h*(1-hs)), (w/2, h),
                      (w, h*(1-hs)), (w*0.7, h*(1-hs)), (w*0.7, 0)]
        else:  # up
            points = [(w*0.3, h), (w*0.3, h*hs), (0, h*hs), (w/2, 0),
                      (w, h*hs), (w*0.7, h*hs), (w*0.7, h)]

        if self._fill[3] > 0:
            draw.polygon(points, fill=self._fill)
        if self._stroke and self._stroke[3] > 0:
            draw.polygon(points, outline=self._stroke, width=self._stroke_width)


class Line(Shape):
    """Line element."""

    def __init__(self, x1: float = 0, y1: float = 0, x2: float = 100, y2: float = 0,
                 color: Tuple = (255, 255, 255, 255), width: int = 2,
                 dash: Optional[List[int]] = None, **kwargs):
        super().__init__(x=x1, y=y1, width=abs(x2-x1), height=abs(y2-y1), **kwargs)
        self._x1, self._y1 = x1, y1
        self._x2, self._y2 = x2, y2
        self._line_color = self._parse_color(color)
        self._line_width = width
        self._line_dash = dash

    def _render_content(self, time, size):
        w, h = max(1, int(abs(self._x2 - self._x1))), max(1, int(abs(self._y2 - self._y1)))
        canvas = PILImage.new("RGBA", (w + 4, h + 4), (0, 0, 0, 0))
        draw = ImageDraw.Draw(canvas)
        lx1 = int(self._x1 - min(self._x1, self._x2)) + 2
        ly1 = int(self._y1 - min(self._y1, self._y2)) + 2
        lx2 = int(self._x2 - min(self._x1, self._x2)) + 2
        ly2 = int(self._y2 - min(self._y1, self._y2)) + 2
        draw.line([(lx1, ly1), (lx2, ly2)], fill=self._line_color, width=self._line_width)
        return canvas
