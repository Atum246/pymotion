"""Image component — display and animate images."""

from __future__ import annotations

from typing import Optional, Tuple

from PIL import Image as PILImage, ImageFilter, ImageEnhance

from pymotion.core.element import Element


class Image(Element):
    """Image element — load, display, and animate images.

    Supports: PNG, JPG, WebP, SVG (rasterized), GIF (first frame), BMP, TIFF
    Features: crop, resize, filters, Ken Burns effect, masks
    """

    def __init__(
        self,
        source: str,
        x: float = 0,
        y: float = 0,
        width: float = 0,
        height: float = 0,
        anchor: str = "top-left",
        z_index: int = 0,
        name: str = "",
        fit: str = "cover",
        crop: Optional[Tuple[int, int, int, int]] = None,
        corner_radius: float = 0,
        **kwargs,
    ):
        super().__init__(x=x, y=y, width=width, height=height, anchor=anchor, z_index=z_index, name=name, **kwargs)
        self._source = source
        self._fit = fit
        self._crop = crop
        self._corner_radius = corner_radius
        self._image: Optional[PILImage.Image] = None
        self._loaded = False

        # Ken Burns
        self._ken_burns = False
        self._kb_start_zoom = 1.0
        self._kb_end_zoom = 1.2
        self._kb_start_x = 0.5
        self._kb_start_y = 0.5
        self._kb_end_x = 0.5
        self._kb_end_y = 0.5

        # Filters
        self._blur_radius = 0
        self._brightness = 1.0
        self._contrast = 1.0
        self._saturation = 1.0
        self._hue_shift = 0

    def _load_image(self) -> PILImage.Image:
        if self._loaded:
            return self._image
        self._loaded = True

        source = self._source
        if source.startswith(("http://", "https://")):
            import urllib.request, io
            with urllib.request.urlopen(source) as resp:
                data = resp.read()
                self._image = PILImage.open(io.BytesIO(data)).convert("RGBA")
        elif source.endswith(".svg"):
            self._image = self._rasterize_svg(source)
        else:
            self._image = PILImage.open(source).convert("RGBA")

        if self._crop:
            self._image = self._image.crop(self._crop)

        return self._image

    @staticmethod
    def _rasterize_svg(path: str) -> PILImage.Image:
        """Rasterize SVG using cairosvg if available, else return placeholder."""
        try:
            import cairosvg, io
            png_data = cairosvg.svg2png(url=path)
            return PILImage.open(io.BytesIO(png_data)).convert("RGBA")
        except ImportError:
            return PILImage.new("RGBA", (100, 100), (128, 128, 128, 255))

    def set_ken_burns(
        self,
        start_zoom: float = 1.0,
        end_zoom: float = 1.2,
        start_pos: Tuple[float, float] = (0.5, 0.5),
        end_pos: Tuple[float, float] = (0.5, 0.5),
    ) -> Image:
        """Enable Ken Burns (pan & zoom) effect."""
        self._ken_burns = True
        self._kb_start_zoom = start_zoom
        self._kb_end_zoom = end_zoom
        self._kb_start_x, self._kb_start_y = start_pos
        self._kb_end_x, self._kb_end_y = end_pos
        return self

    def set_filter(
        self,
        blur: float = 0,
        brightness: float = 1.0,
        contrast: float = 1.0,
        saturation: float = 1.0,
        hue_shift: float = 0,
    ) -> Image:
        self._blur_radius = blur
        self._brightness = brightness
        self._contrast = contrast
        self._saturation = saturation
        self._hue_shift = hue_shift
        return self

    def _render_content(self, time: float, size: Tuple[int, int]) -> Optional[PILImage.Image]:
        img = self._load_image()
        if img is None:
            return None

        w, h = size
        iw, ih = img.size

        # Apply Ken Burns
        if self._ken_burns:
            duration = self._duration or 5.0
            progress = min(1.0, time / duration) if duration > 0 else 0
            from pymotion.easing import Easing
            t = Easing.get("ease_in_out_quad")(progress)

            zoom = self._kb_start_zoom + (self._kb_end_zoom - self._kb_start_zoom) * t
            cx = self._kb_start_x + (self._kb_end_x - self._kb_start_x) * t
            cy = self._kb_start_y + (self._kb_end_y - self._kb_start_y) * t

            # Apply zoom
            new_w = int(iw * zoom)
            new_h = int(ih * zoom)
            img = img.resize((new_w, new_h), PILImage.LANCZOS)

            # Crop to center
            crop_x = int(cx * new_w - w / 2)
            crop_y = int(cy * new_h - h / 2)
            crop_x = max(0, min(crop_x, new_w - w))
            crop_y = max(0, min(crop_y, new_h - h))
            img = img.crop((crop_x, crop_y, crop_x + w, crop_y + h))
        else:
            # Resize to fit
            if self._fit == "cover":
                scale = max(w / iw, h / ih)
                new_w = int(iw * scale)
                new_h = int(ih * scale)
                img = img.resize((new_w, new_h), PILImage.LANCZOS)
                left = (new_w - w) // 2
                top = (new_h - h) // 2
                img = img.crop((left, top, left + w, top + h))
            elif self._fit == "contain":
                scale = min(w / iw, h / ih)
                new_w = int(iw * scale)
                new_h = int(ih * scale)
                img = img.resize((new_w, new_h), PILImage.LANCZOS)
                canvas = PILImage.new("RGBA", (w, h), (0, 0, 0, 0))
                canvas.paste(img, ((w - new_w) // 2, (h - new_h) // 2))
                img = canvas
            elif self._fit == "stretch":
                img = img.resize((w, h), PILImage.LANCZOS)
            elif self._fit == "fill":
                img = img.resize((w, h), PILImage.LANCZOS)

        # Apply filters
        if self._brightness != 1.0:
            img = ImageEnhance.Brightness(img).enhance(self._brightness)
        if self._contrast != 1.0:
            img = ImageEnhance.Contrast(img).enhance(self._contrast)
        if self._saturation != 1.0:
            img = ImageEnhance.Color(img).enhance(self._saturation)
        if self._blur_radius > 0:
            img = img.filter(ImageFilter.GaussianBlur(radius=self._blur_radius))

        # Apply corner radius
        if self._corner_radius > 0 and img.mode == "RGBA":
            mask = PILImage.new("L", img.size, 0)
            from PIL import ImageDraw as _ID
            _ID.Draw(mask).rounded_rectangle([0, 0, img.width - 1, img.height - 1],
                                              radius=int(self._corner_radius), fill=255)
            img.putalpha(mask)

        return img

    def __repr__(self) -> str:
        return f"Image({self._source!r}, fit={self._fit!r})"
