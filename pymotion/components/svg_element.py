"""SVG element — import and render SVG files."""

from __future__ import annotations

from typing import Optional, Tuple

from PIL import Image as PILImage

from pymotion.core.element import Element


class SVGElement(Element):
    """SVG element — render SVG files as rasterized images.

    Requires cairosvg for rendering. Falls back to placeholder if not available.
    """

    def __init__(
        self,
        source: str = "",
        svg_data: str = "",
        x: float = 0,
        y: float = 0,
        width: float = 0,
        height: float = 0,
        anchor: str = "top-left",
        z_index: int = 0,
        name: str = "",
        scale: float = 1.0,
        **kwargs,
    ):
        super().__init__(x=x, y=y, width=width, height=height, anchor=anchor, z_index=z_index, name=name, **kwargs)
        self._source = source
        self._svg_data = svg_data
        self._scale = scale
        self._cache: Optional[PILImage.Image] = None

    def _rasterize(self, width: int, height: int) -> PILImage.Image:
        if self._cache:
            return self._cache

        try:
            import cairosvg, io
            if self._source:
                png_data = cairosvg.svg2png(
                    url=self._source,
                    output_width=int(width * self._scale),
                    output_height=int(height * self._scale),
                )
            elif self._svg_data:
                png_data = cairosvg.svg2png(
                    bytestring=self._svg_data.encode(),
                    output_width=int(width * self._scale),
                    output_height=int(height * self._scale),
                )
            else:
                return PILImage.new("RGBA", (width, height), (0, 0, 0, 0))

            self._cache = PILImage.open(io.BytesIO(png_data)).convert("RGBA")
            return self._cache
        except ImportError:
            # Fallback: render placeholder
            img = PILImage.new("RGBA", (width, height), (128, 128, 128, 100))
            return img

    def _render_content(self, time: float, size: Tuple[int, int]) -> Optional[PILImage.Image]:
        w, h = size
        if w <= 0 or h <= 0:
            return None
        return self._rasterize(w, h)

    def __repr__(self) -> str:
        return f"SVGElement({self._source!r})"
