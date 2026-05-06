"""Transition effects between scenes."""

from __future__ import annotations

import math
from typing import Callable, Optional, Tuple

import numpy as np
from PIL import Image as PILImage

from pymotion.easing import Easing


class Transition:
    """Transition effect applied between two scenes.

    Built-in transitions: FADE, DISSOLVE, WIPE_LEFT, WIPE_RIGHT, WIPE_UP, WIPE_DOWN,
    SLIDE_LEFT, SLIDE_RIGHT, SLIDE_UP, SLIDE_DOWN, ZOOM_IN, ZOOM_OUT,
    BLUR, PIXELATE, GLITCH, SHATTER, MORPH, IRIS, CLOCK, BARN_DOOR, etc.
    """

    def __init__(
        self,
        duration: float = 1.0,
        easing: str = "ease_in_out_quad",
        name: str = "transition",
    ):
        self.duration = duration
        self.easing = easing
        self.name = name

    def apply(
        self, from_frame: PILImage.Image, to_frame: PILImage.Image, progress: float
    ) -> PILImage.Image:
        """Apply transition between two frames at progress [0..1].

        Args:
            from_frame: The outgoing scene frame
            to_frame: The incoming scene frame
            progress: Transition progress from 0.0 to 1.0

        Returns:
            Blended frame
        """
        t = Easing.get(self.easing)(progress)
        return self._apply_transition(from_frame, to_frame, t)

    def _apply_transition(
        self, from_frame: PILImage.Image, to_frame: PILImage.Image, t: float
    ) -> PILImage.Image:
        """Override in subclasses for custom transitions."""
        return Transition._cross_dissolve(from_frame, to_frame, t)

    @staticmethod
    def _cross_dissolve(a: PILImage.Image, b: PILImage.Image, t: float) -> PILImage.Image:
        return PILImage.blend(a.convert("RGBA"), b.convert("RGBA"), t)

    # ── Built-in Transitions ────────────────────────────────

    @classmethod
    def FADE(cls, duration: float = 1.0, easing: str = "ease_in_out_quad") -> Transition:
        """Fade through black."""
        class _Fade(Transition):
            def _apply_transition(self, a, b, t):
                a_arr = np.array(a.convert("RGBA"), dtype=np.float32)
                b_arr = np.array(b.convert("RGBA"), dtype=np.float32)
                # Fade to black then fade in
                if t < 0.5:
                    result = a_arr * (1 - t * 2)
                else:
                    result = b_arr * ((t - 0.5) * 2)
                return PILImage.fromarray(np.clip(result, 0, 255).astype(np.uint8), "RGBA")
        return _Fade(duration=duration, easing=easing, name="fade")

    @classmethod
    def DISSOLVE(cls, duration: float = 1.0, easing: str = "linear") -> Transition:
        """Cross dissolve."""
        class _Dissolve(Transition):
            def _apply_transition(self, a, b, t):
                return PILImage.blend(a.convert("RGBA"), b.convert("RGBA"), t)
        return _Dissolve(duration=duration, easing=easing, name="dissolve")

    @classmethod
    def WIPE_LEFT(cls, duration: float = 1.0, easing: str = "ease_in_out_quad") -> Transition:
        """Wipe from right to left."""
        return Transition._make_wipe("left", duration, easing)

    @classmethod
    def WIPE_RIGHT(cls, duration: float = 1.0, easing: str = "ease_in_out_quad") -> Transition:
        """Wipe from left to right."""
        return Transition._make_wipe("right", duration, easing)

    @classmethod
    def WIPE_UP(cls, duration: float = 1.0, easing: str = "ease_in_out_quad") -> Transition:
        """Wipe from bottom to top."""
        return Transition._make_wipe("up", duration, easing)

    @classmethod
    def WIPE_DOWN(cls, duration: float = 1.0, easing: str = "ease_in_out_quad") -> Transition:
        """Wipe from top to bottom."""
        return Transition._make_wipe("down", duration, easing)

    @classmethod
    def _make_wipe(cls, direction: str, duration: float, easing: str) -> Transition:
        class _Wipe(Transition):
            def _apply_transition(self, a, b, t):
                a_arr = np.array(a.convert("RGBA"))
                b_arr = np.array(b.convert("RGBA"))
                h, w = a_arr.shape[:2]
                mask = np.zeros((h, w), dtype=np.float32)

                if direction == "right":
                    col = int(w * t)
                    mask[:, :col] = 1.0
                elif direction == "left":
                    col = int(w * (1 - t))
                    mask[:, col:] = 1.0
                elif direction == "down":
                    row = int(h * t)
                    mask[:row, :] = 1.0
                elif direction == "up":
                    row = int(h * (1 - t))
                    mask[row:, :] = 1.0

                mask = mask[:, :, np.newaxis]
                result = a_arr * (1 - mask) + b_arr * mask
                return PILImage.fromarray(result.astype(np.uint8), "RGBA")
        return _Wipe(duration=duration, easing=easing, name=f"wipe_{direction}")

    @classmethod
    def SLIDE_LEFT(cls, duration: float = 1.0, easing: str = "ease_in_out_quad") -> Transition:
        """Slide incoming scene from right to left."""
        return Transition._make_slide("left", duration, easing)

    @classmethod
    def SLIDE_RIGHT(cls, duration: float = 1.0, easing: str = "ease_in_out_quad") -> Transition:
        """Slide incoming scene from left to right."""
        return Transition._make_slide("right", duration, easing)

    @classmethod
    def SLIDE_UP(cls, duration: float = 1.0, easing: str = "ease_in_out_quad") -> Transition:
        """Slide incoming scene from bottom to top."""
        return Transition._make_slide("up", duration, easing)

    @classmethod
    def SLIDE_DOWN(cls, duration: float = 1.0, easing: str = "ease_in_out_quad") -> Transition:
        """Slide incoming scene from top to bottom."""
        return Transition._make_slide("down", duration, easing)

    @classmethod
    def _make_slide(cls, direction: str, duration: float, easing: str) -> Transition:
        class _Slide(Transition):
            def _apply_transition(self, a, b, t):
                a_arr = np.array(a.convert("RGBA"))
                b_arr = np.array(b.convert("RGBA"))
                h, w = a_arr.shape[:2]
                result = np.zeros_like(a_arr)

                if direction == "right":
                    offset = int(w * (t - 1))
                    result[:, :w + offset] = a_arr[:, -offset:]
                    result[:, offset:] = b_arr[:, :w - offset]
                elif direction == "left":
                    offset = int(w * (1 - t))
                    result[:, :offset] = a_arr[:, w - offset:]
                    result[:, offset:] = b_arr[:, :w - offset]
                elif direction == "down":
                    offset = int(h * (t - 1))
                    result[:h + offset, :] = a_arr[-offset:, :]
                    result[offset:, :] = b_arr[:h - offset, :]
                elif direction == "up":
                    offset = int(h * (1 - t))
                    result[:offset, :] = a_arr[h - offset:, :]
                    result[offset:, :] = b_arr[:h - offset, :]

                return PILImage.fromarray(result, "RGBA")
        return _Slide(duration=duration, easing=easing, name=f"slide_{direction}")

    @classmethod
    def ZOOM_IN(cls, duration: float = 1.0, easing: str = "ease_in_out_quad") -> Transition:
        """Zoom into incoming scene."""
        class _ZoomIn(Transition):
            def _apply_transition(self, a, b, t):
                w, h = a.size
                scale = 0.5 + t * 0.5
                new_w, new_h = int(w * scale), int(h * scale)
                b_scaled = b.convert("RGBA").resize((new_w, new_h), PILImage.LANCZOS)
                result = a.convert("RGBA").copy()
                offset_x = (w - new_w) // 2
                offset_y = (h - new_h) // 2
                result.alpha_composite(b_scaled, (offset_x, offset_y))
                # Fade out from frame
                if t < 1.0:
                    result = PILImage.blend(a.convert("RGBA"), result, t)
                return result
        return _ZoomIn(duration=duration, easing=easing, name="zoom_in")

    @classmethod
    def ZOOM_OUT(cls, duration: float = 1.0, easing: str = "ease_in_out_quad") -> Transition:
        """Zoom out from outgoing scene to incoming scene."""
        class _ZoomOut(Transition):
            def _apply_transition(self, a, b, t):
                w, h = a.size
                scale = 1.0 + t * 0.5
                new_w, new_h = int(w * scale), int(h * scale)
                a_scaled = a.convert("RGBA").resize((new_w, new_h), PILImage.LANCZOS)
                result = b.convert("RGBA").copy()
                offset_x = (w - new_w) // 2
                offset_y = (h - new_h) // 2
                result.alpha_composite(a_scaled, (offset_x, offset_y))
                if t < 1.0:
                    result = PILImage.blend(result, b.convert("RGBA"), t)
                return result
        return _ZoomOut(duration=duration, easing=easing, name="zoom_out")

    @classmethod
    def BLUR(cls, duration: float = 1.0, easing: str = "ease_in_out_quad") -> Transition:
        """Blur transition — blur outgoing, swap, unblur incoming."""
        class _Blur(Transition):
            def _apply_transition(self, a, b, t):
                from pymotion.effects.blur import GaussianBlur
                if t < 0.5:
                    blur_amount = t * 2 * 30
                    return GaussianBlur(radius=blur_amount).apply(a.convert("RGBA"), 0)
                else:
                    blur_amount = (1 - t) * 2 * 30
                    return GaussianBlur(radius=blur_amount).apply(b.convert("RGBA"), 0)
        return _Blur(duration=duration, easing=easing, name="blur")

    @classmethod
    def PIXELATE(cls, duration: float = 1.0, easing: str = "ease_in_out_quad") -> Transition:
        """Pixelate transition."""
        class _Pixelate(Transition):
            def _apply_transition(self, a, b, t):
                w, h = a.size
                if t < 0.5:
                    block_size = max(1, int((1 - t * 2) * 1) + int(t * 2 * 40))
                    small = a.convert("RGBA").resize((w // block_size, h // block_size), PILImage.NEAREST)
                    return small.resize((w, h), PILImage.NEAREST)
                else:
                    block_size = max(1, int((t - 0.5) * 2 * 40))
                    if block_size <= 1:
                        return b.convert("RGBA")
                    small = b.convert("RGBA").resize((w // block_size, h // block_size), PILImage.NEAREST)
                    return small.resize((w, h), PILImage.NEAREST)
        return _Pixelate(duration=duration, easing=easing, name="pixelate")

    @classmethod
    def GLITCH(cls, duration: float = 1.0, easing: str = "linear") -> Transition:
        """Glitch transition with RGB split and scanlines."""
        class _Glitch(Transition):
            def _apply_transition(self, a, b, t):
                a_arr = np.array(a.convert("RGBA"), dtype=np.float32)
                b_arr = np.array(b.convert("RGBA"), dtype=np.float32)
                h, w = a_arr.shape[:2]

                # Random horizontal slices
                result = a_arr.copy() if t < 0.5 else b_arr.copy()
                num_slices = int(5 + t * 20)
                for _ in range(num_slices):
                    y = np.random.randint(0, h)
                    slice_h = np.random.randint(5, 50)
                    x_offset = np.random.randint(-30, 30)
                    src = b_arr if t > 0.3 else a_arr
                    y_end = min(y + slice_h, h)
                    if x_offset >= 0:
                        result[y:y_end, x_offset:] = src[y:y_end, :w - x_offset]
                    else:
                        result[y:y_end, :w + x_offset] = src[y:y_end, -x_offset:]

                # RGB channel split
                if 0.2 < t < 0.8:
                    shift = int(math.sin(t * math.pi * 4) * 15)
                    result[:, shift:, 0] = result[:, :w - shift, 0]  # Red shift
                    result[:, :w - shift, 2] = result[:, shift:, 2]  # Blue shift

                return PILImage.fromarray(np.clip(result, 0, 255).astype(np.uint8), "RGBA")
        return _Glitch(duration=duration, easing=easing, name="glitch")

    @classmethod
    def IRIS(cls, duration: float = 1.0, easing: str = "ease_in_out_quad") -> Transition:
        """Iris/circle transition."""
        class _Iris(Transition):
            def _apply_transition(self, a, b, t):
                a_arr = np.array(a.convert("RGBA"))
                b_arr = np.array(b.convert("RGBA"))
                h, w = a_arr.shape[:2]
                cy, cx = h // 2, w // 2
                max_r = math.sqrt(cx ** 2 + cy ** 2)
                r = max_r * t

                Y, X = np.ogrid[:h, :w]
                mask = ((X - cx) ** 2 + (Y - cy) ** 2) <= r ** 2
                mask = mask[:, :, np.newaxis]

                result = np.where(mask, b_arr, a_arr)
                return PILImage.fromarray(result.astype(np.uint8), "RGBA")
        return _Iris(duration=duration, easing=easing, name="iris")

    @classmethod
    def CLOCK(cls, duration: float = 1.0, easing: str = "linear") -> Transition:
        """Clock wipe transition."""
        class _Clock(Transition):
            def _apply_transition(self, a, b, t):
                a_arr = np.array(a.convert("RGBA"))
                b_arr = np.array(b.convert("RGBA"))
                h, w = a_arr.shape[:2]
                cy, cx = h // 2, w // 2

                Y, X = np.ogrid[:h, :w]
                angles = np.arctan2(Y - cy, X - cx) + math.pi
                max_angle = 2 * math.pi * t
                mask = angles <= max_angle
                mask = mask[:, :, np.newaxis]

                result = np.where(mask, b_arr, a_arr)
                return PILImage.fromarray(result.astype(np.uint8), "RGBA")
        return _Clock(duration=duration, easing=easing, name="clock")

    @classmethod
    def BARN_DOOR(cls, duration: float = 1.0, easing: str = "ease_in_out_quad") -> Transition:
        """Barn door — opens from center vertically."""
        class _BarnDoor(Transition):
            def _apply_transition(self, a, b, t):
                a_arr = np.array(a.convert("RGBA"))
                b_arr = np.array(b.convert("RGBA"))
                h, w = a_arr.shape[:2]
                gap = int(w / 2 * t)
                result = b_arr.copy()
                result[:, :w // 2 - gap] = a_arr[:, :w // 2 - gap]
                result[:, w // 2 + gap:] = a_arr[:, w // 2 + gap:]
                return PILImage.fromarray(result, "RGBA")
        return _BarnDoor(duration=duration, easing=easing, name="barn_door")

    @classmethod
    def RANDOM(cls, duration: float = 1.0, easing: str = "ease_in_out_quad") -> Transition:
        """Random transition — picks a random built-in transition."""
        import random
        choices = [
            Transition.DISSOLVE, Transition.WIPE_LEFT, Transition.WIPE_RIGHT,
            Transition.SLIDE_LEFT, Transition.SLIDE_UP, Transition.ZOOM_IN,
            Transition.BLUR, Transition.IRIS, Transition.CLOCK,
        ]
        return random.choice(choices)(duration=duration, easing=easing)

    def __repr__(self) -> str:
        return f"Transition({self.name!r}, duration={self.duration})"
