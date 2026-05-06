"""Layer — a rendering layer that can hold elements with compositing controls."""

from __future__ import annotations

from typing import Optional, Tuple

from PIL import Image as PILImage

from pymotion.core.group import Group


class Layer(Group):
    """A compositing layer that can hold elements with blend modes and opacity.

    Layers are the primary organizational unit for rendering — elements are drawn
    onto layers which are then composited together.
    """

    def __init__(
        self,
        name: str = "",
        x: float = 0,
        y: float = 0,
        width: float = 1920,
        height: float = 1080,
        blend_mode: str = "normal",
        opacity: float = 1.0,
        z_index: int = 0,
        visible: bool = True,
    ):
        super().__init__(x=x, y=y, width=width, height=height, name=name, z_index=z_index, visible=visible)
        self.blend_mode = blend_mode
        self.opacity.set(opacity)

    def render(self, time: float, canvas: Optional[PILImage.Image] = None) -> PILImage.Image:
        """Render this layer and composite onto canvas if provided."""
        self._apply_layout(time)

        w, h = self.get_size(time)
        w, h = max(1, int(w)), max(1, int(h))

        frame = PILImage.new("RGBA", (w, h), (0, 0, 0, 0))

        # Render all children
        for child in sorted(self._children, key=lambda c: c.z_index):
            if not child.is_visible_at(time):
                continue
            child_frame = child.render(time)
            cx, cy = child.get_position(time)
            ax, ay = child.get_anchor_offset(time)
            px = int(cx - ax)
            py = int(cy - ay)
            if child_frame.mode == "RGBA":
                frame.alpha_composite(child_frame, (max(0, px), max(0, py)))
            else:
                frame.paste(child_frame, (px, py))

        # Apply effects
        frame = self._apply_effects(frame, time)

        # Apply layer opacity
        opacity = self.opacity.at(time)
        if opacity < 1.0:
            frame = self._apply_opacity(frame, opacity)

        # Composite onto canvas
        if canvas is not None and frame.mode == "RGBA":
            result = canvas.copy()
            if self.blend_mode == "normal":
                result.alpha_composite(frame)
            else:
                result = self._blend(result, frame, self.blend_mode)
            return result

        return frame

    @staticmethod
    def _blend(base: PILImage.Image, overlay: PILImage.Image, mode: str) -> PILImage.Image:
        """Apply blend mode between two RGBA images."""
        import numpy as np

        base_arr = np.array(base, dtype=np.float32) / 255.0
        over_arr = np.array(overlay, dtype=np.float32) / 255.0

        alpha = over_arr[:, :, 3:4]
        rgb_over = over_arr[:, :, :3]
        rgb_base = base_arr[:, :, :3]

        if mode == "multiply":
            blended = rgb_base * rgb_over
        elif mode == "screen":
            blended = 1 - (1 - rgb_base) * (1 - rgb_over)
        elif mode == "overlay":
            blended = np.where(rgb_base < 0.5, 2 * rgb_base * rgb_over, 1 - 2 * (1 - rgb_base) * (1 - rgb_over))
        elif mode == "dodge":
            blended = np.clip(rgb_base / (1 - rgb_over + 1e-6), 0, 1)
        elif mode == "burn":
            blended = np.clip(1 - (1 - rgb_base) / (rgb_over + 1e-6), 0, 1)
        elif mode == "hard_light":
            blended = np.where(rgb_over < 0.5, 2 * rgb_base * rgb_over, 1 - 2 * (1 - rgb_base) * (1 - rgb_over))
        elif mode == "soft_light":
            blended = np.where(
                rgb_over < 0.5,
                rgb_base - (1 - 2 * rgb_over) * rgb_base * (1 - rgb_base),
                rgb_base + (2 * rgb_over - 1) * (np.clip(rgb_base, 0.25, 0.75) - rgb_base),
            )
        elif mode == "difference":
            blended = np.abs(rgb_base - rgb_over)
        elif mode == "exclusion":
            blended = rgb_base + rgb_over - 2 * rgb_base * rgb_over
        elif mode == "color_dodge":
            blended = np.clip(rgb_base / (1 - rgb_over + 1e-6), 0, 1)
        elif mode == "color_burn":
            blended = np.clip(1 - (1 - rgb_base) / (rgb_over + 1e-6), 0, 1)
        else:
            blended = rgb_over

        result_rgb = rgb_base * (1 - alpha) + blended * alpha
        result_alpha = np.maximum(base_arr[:, :, 3:4], over_arr[:, :, 3:4])
        result = np.concatenate([result_rgb, result_alpha], axis=2)
        result = np.clip(result * 255, 0, 255).astype(np.uint8)

        return PILImage.fromarray(result, "RGBA")

    def __repr__(self) -> str:
        return f"Layer(name={self.name!r}, blend={self.blend_mode}, children={len(self._children)})"
