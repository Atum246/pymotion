"""Color effects — brightness, contrast, saturation, hue, grading."""

from __future__ import annotations

from typing import Tuple, Optional, List

from PIL import Image as PILImage, ImageEnhance, ImageOps


class ColorEffect:
    """Base color effect."""
    def apply(self, frame: PILImage.Image, time: float) -> PILImage.Image:
        return frame


class Brightness(ColorEffect):
    def __init__(self, factor: float = 1.0):
        self.factor = factor
    def apply(self, frame, time):
        return ImageEnhance.Brightness(frame).enhance(self.factor)


class Contrast(ColorEffect):
    def __init__(self, factor: float = 1.0):
        self.factor = factor
    def apply(self, frame, time):
        return ImageEnhance.Contrast(frame).enhance(self.factor)


class Saturation(ColorEffect):
    def __init__(self, factor: float = 1.0):
        self.factor = factor
    def apply(self, frame, time):
        return ImageEnhance.Color(frame).enhance(self.factor)


class HueShift(ColorEffect):
    def __init__(self, degrees: float = 0):
        self.degrees = degrees
    def apply(self, frame, time):
        import numpy as np
        arr = np.array(frame.convert("HSV"), dtype=np.float32)
        arr[:, :, 0] = (arr[:, :, 0] + self.degrees / 2) % 180
        return PILImage.fromarray(arr.astype(np.uint8), "HSV").convert("RGBA")


class Sepia(ColorEffect):
    def apply(self, frame, time):
        gray = frame.convert("L").convert("RGBA")
        import numpy as np
        arr = np.array(gray, dtype=np.float32)
        result = np.zeros_like(arr)
        result[:, :, 0] = np.clip(arr[:, :, 0] * 1.2, 0, 255)
        result[:, :, 1] = np.clip(arr[:, :, 0] * 1.0, 0, 255)
        result[:, :, 2] = np.clip(arr[:, :, 0] * 0.8, 0, 255)
        result[:, :, 3] = arr[:, :, 3] if arr.shape[2] > 3 else 255
        return PILImage.fromarray(result.astype(np.uint8), "RGBA")


class Grayscale(ColorEffect):
    def apply(self, frame, time):
        return frame.convert("L").convert("RGBA")


class Invert(ColorEffect):
    def apply(self, frame, time):
        from PIL import ImageOps
        if frame.mode == "RGBA":
            r, g, b, a = frame.split()
            rgb = PILImage.merge("RGB", (r, g, b))
            inverted = ImageOps.invert(rgb)
            r2, g2, b2 = inverted.split()
            return PILImage.merge("RGBA", (r2, g2, b2, a))
        return ImageOps.invert(frame)


class TintColor(ColorEffect):
    def __init__(self, color: Tuple = (255, 0, 0, 50)):
        self.color = color
    def apply(self, frame, time):
        overlay = PILImage.new("RGBA", frame.size, self.color)
        return PILImage.alpha_composite(frame.convert("RGBA"), overlay)


class ColorGrade(ColorEffect):
    def __init__(self, shadows: Tuple = (0, 0, 0), midtones: Tuple = (128, 128, 128),
                 highlights: Tuple = (255, 255, 255)):
        self.shadows = shadows
        self.midtones = midtones
        self.highlights = highlights

    def apply(self, frame, time):
        import numpy as np
        arr = np.array(frame.convert("RGBA"), dtype=np.float32)
        rgb = arr[:, :, :3] / 255.0
        # Simple 3-way color correction
        shadows = np.array(self.shadows) / 255.0
        midtones = np.array(self.midtones) / 255.0
        highlights = np.array(self.highlights) / 255.0

        lum = np.mean(rgb, axis=2, keepdims=True)
        shadow_mask = np.clip(1 - lum * 2, 0, 1)
        highlight_mask = np.clip(lum * 2 - 1, 0, 1)
        mid_mask = 1 - shadow_mask - highlight_mask

        result = rgb * (shadow_mask * shadows + mid_mask * midtones + highlight_mask * highlights)
        arr[:, :, :3] = np.clip(result * 255, 0, 255)
        return PILImage.fromarray(arr.astype(np.uint8), "RGBA")


class LUT(ColorEffect):
    """Apply a LUT (Look-Up Table) color grade."""
    def __init__(self, lut_data: Optional[List] = None):
        self.lut_data = lut_data

    def apply(self, frame, time):
        # Simplified LUT application
        if self.lut_data is None:
            return frame
        return frame  # Full LUT implementation would load .cube files
