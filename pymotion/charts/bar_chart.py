"""Bar chart component."""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

from PIL import Image as PILImage, ImageDraw

from pymotion.charts.base_chart import BaseChart
from pymotion.components.text import _get_font


class BarChart(BaseChart):
    """Animated bar chart — vertical, horizontal, stacked, grouped."""

    def __init__(self, labels: List[str] = None, values: List[float] = None,
                 orientation: str = "vertical", stacked: bool = False, **kwargs):
        super().__init__(**kwargs)
        self._labels = labels or []
        self._values = values or []
        self._orientation = orientation
        self._stacked = stacked
        self._series: List[Dict] = []

    def add_series(self, name: str, values: List[float], color: Optional[Tuple] = None) -> 'BarChart':
        self._series.append({"name": name, "values": values, "color": color})
        return self

    def _render_content(self, time, size):
        w, h = size
        canvas = PILImage.new("RGBA", (w, h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(canvas)
        self._draw_background(draw, w, h)
        self._draw_title(draw, w)

        pt, pr, pb, pl = self._padding
        chart_x, chart_y = int(pl), int(pt)
        chart_w, chart_h = int(w - pl - pr), int(h - pt - pb)

        progress = self._get_animation_progress(time)
        font = _get_font(size=self._font_size)

        if self._series:
            # Multi-series
            num_bars = len(self._labels)
            if num_bars == 0:
                return canvas
            num_series = len(self._series)
            group_w = chart_w / num_bars
            bar_w = group_w / (num_series + 1)

            max_val = max(max(s["values"]) for s in self._series) or 1
            self._draw_grid(draw, chart_x, chart_y, chart_w, chart_h)

            for bi, label in enumerate(self._labels):
                for si, series in enumerate(self._series):
                    if bi >= len(series["values"]):
                        continue
                    val = series["values"][bi] * progress
                    bar_h = (val / max_val) * chart_h * 0.8
                    color = series.get("color") or self._colors[si % len(self._colors)]
                    bx = chart_x + bi * group_w + si * bar_w + bar_w * 0.2
                    by = chart_y + chart_h - bar_h
                    draw.rectangle([bx, by, bx + bar_w * 0.8, chart_y + chart_h], fill=color)

                    if self._show_values and progress > 0.9:
                        draw.text((bx + 2, by - self._font_size), str(int(series["values"][bi])),
                                  fill=self._text_color, font=font)

                # Label
                lx = chart_x + bi * group_w + group_w / 2
                draw.text((lx - 10, chart_y + chart_h + 5), label, fill=self._text_color, font=font)

            # Legend
            if self._show_legend:
                self._draw_legend(draw, w, h, self._series)
        else:
            # Single series
            values = self._values
            if not values:
                return canvas
            num_bars = len(values)
            max_val = max(values) or 1
            bar_w = chart_w / (num_bars * 1.5)

            self._draw_grid(draw, chart_x, chart_y, chart_w, chart_h)

            for i, val in enumerate(values):
                bar_h = (val / max_val) * chart_h * 0.8 * progress
                color = self._colors[i % len(self._colors)]
                bx = chart_x + i * bar_w * 1.5 + bar_w * 0.25
                by = chart_y + chart_h - bar_h
                draw.rectangle([bx, by, bx + bar_w, chart_y + chart_h], fill=color)

                if i < len(self._labels):
                    draw.text((bx, chart_y + chart_h + 5), self._labels[i], fill=self._text_color, font=font)

                if self._show_values and progress > 0.9:
                    draw.text((bx + 2, by - self._font_size), str(int(val)), fill=self._text_color, font=font)

        self._draw_axes(draw, chart_x, chart_y, chart_w, chart_h)
        return canvas

    def _draw_legend(self, draw, w, h, series):
        font = _get_font(size=max(12, self._font_size - 2))
        lx = w - self._padding[1]
        ly = self._padding[0]
        for i, s in enumerate(series):
            color = s.get("color") or self._colors[i % len(self._colors)]
            draw.rectangle([lx - 120, ly, lx - 108, ly + 12], fill=color)
            draw.text((lx - 105, ly - 2), s["name"], fill=self._text_color, font=font)
            ly += 20


class LineChart(BaseChart):
    """Animated line chart with multiple series."""

    def __init__(self, labels: List[str] = None, values: List[float] = None,
                 fill_area: bool = False, smooth: bool = False, **kwargs):
        super().__init__(**kwargs)
        self._labels = labels or []
        self._values = values or []
        self._fill_area = fill_area
        self._smooth = smooth
        self._series: List[Dict] = []

    def add_series(self, name: str, values: List[float], color: Optional[Tuple] = None) -> 'LineChart':
        self._series.append({"name": name, "values": values, "color": color})
        return self

    def _render_content(self, time, size):
        w, h = size
        canvas = PILImage.new("RGBA", (w, h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(canvas)
        self._draw_background(draw, w, h)
        self._draw_title(draw, w)

        pt, pr, pb, pl = self._padding
        chart_x, chart_y = int(pl), int(pt)
        chart_w, chart_h = int(w - pl - pr), int(h - pt - pb)
        progress = self._get_animation_progress(time)

        self._draw_grid(draw, chart_x, chart_y, chart_w, chart_h)
        font = _get_font(size=self._font_size)

        all_series = self._series if self._series else [{"name": "", "values": self._values, "color": self._colors[0]}]

        for si, series in enumerate(all_series):
            values = series["values"]
            if not values:
                continue
            max_val = max(values) or 1
            color = series.get("color") or self._colors[si % len(self._colors)]

            points = []
            for i, val in enumerate(values):
                px = chart_x + (i / max(1, len(values) - 1)) * chart_w
                py = chart_y + chart_h - (val / max_val) * chart_h * progress
                points.append((px, py))

            # Draw fill
            if self._fill_area and len(points) > 1:
                fill_points = list(points) + [(points[-1][0], chart_y + chart_h), (points[0][0], chart_y + chart_h)]
                fill_color = (*color[:3], color[3] // 3 if len(color) > 3 else 80)
                draw.polygon(fill_points, fill=fill_color)

            # Draw line
            if len(points) > 1:
                draw.line(points, fill=color, width=3)

            # Draw dots
            for px, py in points:
                draw.ellipse([px - 4, py - 4, px + 4, py + 4], fill=color)

        # X labels
        if self._labels:
            for i, label in enumerate(self._labels):
                lx = chart_x + (i / max(1, len(self._labels) - 1)) * chart_w
                draw.text((lx - 10, chart_y + chart_h + 5), label, fill=self._text_color, font=font)

        if self._show_legend and self._series:
            self._draw_legend(draw, w, h, self._series)

        self._draw_axes(draw, chart_x, chart_y, chart_w, chart_h)
        return canvas

    def _draw_legend(self, draw, w, h, series):
        font = _get_font(size=max(12, self._font_size - 2))
        lx = w - self._padding[1]
        ly = self._padding[0]
        for i, s in enumerate(series):
            color = s.get("color") or self._colors[i % len(self._colors)]
            draw.rectangle([lx - 120, ly, lx - 108, ly + 12], fill=color)
            draw.text((lx - 105, ly - 2), s["name"], fill=self._text_color, font=font)
            ly += 20
