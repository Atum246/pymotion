"""Pie and Donut chart components."""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple

from PIL import Image as PILImage, ImageDraw

from pymotion.charts.base_chart import BaseChart
from pymotion.components.text import _get_font


class PieChart(BaseChart):
    """Animated pie chart."""

    def __init__(self, labels: List[str] = None, values: List[float] = None, **kwargs):
        kwargs.setdefault("show_grid", False)
        super().__init__(**kwargs)
        self._labels = labels or []
        self._values = values or []

    def _render_content(self, time, size):
        w, h = size
        canvas = PILImage.new("RGBA", (w, h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(canvas)
        self._draw_background(draw, w, h)
        self._draw_title(draw, w)

        values = self._values
        if not values:
            return canvas

        total = sum(values) or 1
        progress = self._get_animation_progress(time)
        cx, cy = w // 2, h // 2 + 10
        r = min(w, h) // 2 - 60
        font = _get_font(size=self._font_size)

        start_angle = -90
        for i, val in enumerate(values):
            sweep = (val / total) * 360 * progress
            color = self._colors[i % len(self._colors)]

            draw.pieslice([cx - r, cy - r, cx + r, cy + r], start_angle, start_angle + sweep, fill=color)

            # Label
            if progress > 0.9 and i < len(self._labels):
                mid_angle = math.radians(start_angle + sweep / 2)
                lx = cx + (r + 25) * math.cos(mid_angle)
                ly = cy + (r + 25) * math.sin(mid_angle)
                draw.text((lx - 20, ly - 8), self._labels[i], fill=self._text_color, font=font)

            start_angle += sweep

        if self._show_legend:
            ly = h - 40
            lx = 20
            for i, label in enumerate(self._labels):
                color = self._colors[i % len(self._colors)]
                draw.rectangle([lx, ly, lx + 12, ly + 12], fill=color)
                draw.text((lx + 16, ly - 2), f"{label} ({int(values[i]/total*100)}%)", fill=self._text_color, font=font)
                lx += font.getlength(f"{label} ({int(values[i]/total*100)}%)") + 30
                if lx > w - 100:
                    lx = 20
                    ly += 20

        return canvas


class DonutChart(PieChart):
    """Donut chart — pie chart with a hole."""

    def _render_content(self, time, size):
        w, h = size
        canvas = super()._render_content(time, size)
        if canvas is None:
            return None

        # Cut out center
        draw = ImageDraw.Draw(canvas)
        cx, cy = w // 2, h // 2 + 10
        r = min(w, h) // 2 - 60
        inner_r = int(r * 0.55)
        draw.ellipse([cx - inner_r, cy - inner_r, cx + inner_r, cy + inner_r], fill=self._bg_color)

        # Center text
        values = self._values
        if values:
            total = sum(values)
            font = _get_font(size=self._title_size, weight="bold")
            text = f"{int(total):,}"
            bbox = font.getbbox(text)
            tw = bbox[2] - bbox[0]
            draw.text((cx - tw // 2, cy - self._title_size // 2), text, fill=self._title_color, font=font)

        return canvas


class ScatterChart(BaseChart):
    """Scatter/bubble chart."""

    def __init__(self, points: List[Tuple[float, float]] = None, sizes: List[float] = None, **kwargs):
        super().__init__(**kwargs)
        self._points = points or []
        self._sizes = sizes or []
        self._series: List[Dict] = []

    def add_series(self, name: str, points: List[Tuple[float, float]], color: Optional[Tuple] = None) -> 'ScatterChart':
        self._series.append({"name": name, "points": points, "color": color})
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

        all_series = self._series if self._series else [{"name": "", "points": self._points, "color": self._colors[0]}]

        for si, series in enumerate(all_series):
            points = series["points"]
            if not points:
                continue
            color = series.get("color") or self._colors[si % len(self._colors)]
            xs = [p[0] for p in points]
            ys = [p[1] for p in points]
            min_x, max_x = min(xs), max(xs)
            min_y, max_y = min(ys), max(ys)
            range_x = max_x - min_x or 1
            range_y = max_y - min_y or 1

            for i, (px, py) in enumerate(points):
                nx = chart_x + ((px - min_x) / range_x) * chart_w
                ny = chart_y + chart_h - ((py - min_y) / range_y) * chart_h * progress
                sz = self._sizes[i] if i < len(self._sizes) else 8
                sz = max(4, int(sz * progress))
                draw.ellipse([nx - sz, ny - sz, nx + sz, ny + sz], fill=color)

        return canvas


class AreaChart(LineChart):
    """Area chart — line chart with filled area."""

    def __init__(self, **kwargs):
        kwargs.setdefault("fill_area", True)
        super().__init__(**kwargs)


class RadarChart(BaseChart):
    """Radar/spider chart."""

    def __init__(self, labels: List[str] = None, values: List[float] = None, **kwargs):
        kwargs.setdefault("show_grid", False)
        super().__init__(**kwargs)
        self._labels = labels or []
        self._values = values or []

    def _render_content(self, time, size):
        w, h = size
        canvas = PILImage.new("RGBA", (w, h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(canvas)
        self._draw_background(draw, w, h)
        self._draw_title(draw, w)

        values = self._values
        if not values:
            return canvas

        cx, cy = w // 2, h // 2 + 10
        r = min(w, h) // 2 - 60
        n = len(values)
        progress = self._get_animation_progress(time)
        font = _get_font(size=self._font_size)
        max_val = max(values) or 1

        # Draw grid rings
        for ring in range(1, 6):
            ring_r = r * ring / 5
            points = []
            for i in range(n):
                angle = 2 * math.pi * i / n - math.pi / 2
                points.append((cx + ring_r * math.cos(angle), cy + ring_r * math.sin(angle)))
            draw.polygon(points, outline=self._grid_color)

        # Draw axes
        for i in range(n):
            angle = 2 * math.pi * i / n - math.pi / 2
            ex = cx + r * math.cos(angle)
            ey = cy + r * math.sin(angle)
            draw.line([(cx, cy), (ex, ey)], fill=self._grid_color)

        # Draw data
        data_points = []
        for i, val in enumerate(values):
            angle = 2 * math.pi * i / n - math.pi / 2
            vr = (val / max_val) * r * progress
            data_points.append((cx + vr * math.cos(angle), cy + vr * math.sin(angle)))

        color = self._colors[0]
        fill_color = (*color[:3], color[3] // 3 if len(color) > 3 else 80)
        draw.polygon(data_points, fill=fill_color, outline=color, width=2)

        for px, py in data_points:
            draw.ellipse([px - 4, py - 4, px + 4, py + 4], fill=color)

        # Labels
        for i in range(min(n, len(self._labels))):
            angle = 2 * math.pi * i / n - math.pi / 2
            lx = cx + (r + 20) * math.cos(angle)
            ly = cy + (r + 20) * math.sin(angle)
            draw.text((lx - 15, ly - 8), self._labels[i], fill=self._text_color, font=font)

        return canvas


class CandlestickChart(BaseChart):
    """Candlestick chart for financial data."""

    def __init__(self, ohlc: List[Dict] = None, **kwargs):
        super().__init__(**kwargs)
        self._ohlc = ohlc or []  # [{"open":, "high":, "low":, "close":}, ...]

    def _render_content(self, time, size):
        w, h = size
        canvas = PILImage.new("RGBA", (w, h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(canvas)
        self._draw_background(draw, w, h)
        self._draw_title(draw, w)

        ohlc = self._ohlc
        if not ohlc:
            return canvas

        pt, pr, pb, pl = self._padding
        chart_x, chart_y = int(pl), int(pt)
        chart_w, chart_h = int(w - pl - pr), int(h - pt - pb)
        progress = self._get_animation_progress(time)

        all_vals = []
        for c in ohlc:
            all_vals.extend([c["high"], c["low"]])
        min_val, max_val = min(all_vals), max(all_vals)
        range_val = max_val - min_val or 1

        candle_w = chart_w / len(ohlc) * 0.7
        gap = chart_w / len(ohlc) * 0.3

        for i, c in enumerate(ohlc):
            x = chart_x + i * (candle_w + gap) + gap / 2

            o = chart_y + chart_h - ((c["open"] - min_val) / range_val) * chart_h * progress
            cl = chart_y + chart_h - ((c["close"] - min_val) / range_val) * chart_h * progress
            hi = chart_y + chart_h - ((c["high"] - min_val) / range_val) * chart_h * progress
            lo = chart_y + chart_h - ((c["low"] - min_val) / range_val) * chart_h * progress

            is_bullish = c["close"] >= c["open"]
            color = (52, 168, 83, 255) if is_bullish else (234, 67, 53, 255)

            # Wick
            draw.line([(x + candle_w / 2, hi), (x + candle_w / 2, lo)], fill=color, width=2)
            # Body
            top = min(o, cl)
            bot = max(o, cl)
            draw.rectangle([x, top, x + candle_w, bot], fill=color)

        return canvas


class HeatmapChart(BaseChart):
    """Heatmap chart."""

    def __init__(self, matrix: List[List[float]] = None, row_labels: List[str] = None,
                 col_labels: List[str] = None, **kwargs):
        kwargs.setdefault("show_grid", False)
        super().__init__(**kwargs)
        self._matrix = matrix or []
        self._row_labels = row_labels or []
        self._col_labels = col_labels or []

    def _render_content(self, time, size):
        w, h = size
        canvas = PILImage.new("RGBA", (w, h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(canvas)
        self._draw_background(draw, w, h)
        self._draw_title(draw, w)

        matrix = self._matrix
        if not matrix:
            return canvas

        pt, pr, pb, pl = self._padding
        chart_x, chart_y = int(pl), int(pt)
        chart_w, chart_h = int(w - pl - pr), int(h - pt - pb)

        rows = len(matrix)
        cols = max(len(row) for row in matrix)
        cell_w = chart_w / cols
        cell_h = chart_h / rows

        all_vals = [v for row in matrix for v in row]
        min_val, max_val = min(all_vals), max(all_vals)
        range_val = max_val - min_val or 1

        font = _get_font(size=max(10, self._font_size - 4))

        for ri, row in enumerate(matrix):
            for ci, val in enumerate(row):
                t = (val - min_val) / range_val
                r = int(66 + (234 - 66) * t)
                g = int(133 + (67 - 133) * t)
                b = int(244 + (53 - 244) * t)
                color = (r, g, b, 255)

                x = chart_x + ci * cell_w
                y = chart_y + ri * cell_h
                draw.rectangle([x, y, x + cell_w - 1, y + cell_h - 1], fill=color)

                # Value text
                val_text = f"{val:.0f}"
                draw.text((x + 5, y + 5), val_text, fill=(255, 255, 255), font=font)

            # Row label
            if ri < len(self._row_labels):
                draw.text((5, chart_y + ri * cell_h + cell_h / 2 - 8), self._row_labels[ri],
                          fill=self._text_color, font=font)

        # Col labels
        for ci in range(cols):
            if ci < len(self._col_labels):
                draw.text((chart_x + ci * cell_w + 5, chart_y - 20), self._col_labels[ci],
                          fill=self._text_color, font=font)

        return canvas


class BubbleChart(ScatterChart):
    """Bubble chart — scatter with sized bubbles."""
    pass
