"""Distortion effects — wave, twirl, pixelate, glitch, chromatic aberration, noise, grain."""

from __future__ import annotations

import math
import random
from typing import Tuple

import numpy as np
from PIL import Image as PILImage, ImageFilter


class DistortEffect:
    def apply(self, frame: PILImage.Image, time: float) -> PILImage.Image:
        return frame


class Wave(DistortEffect):
    """Wave distortion effect."""
    def __init__(self, amplitude: float = 10, frequency: float = 3, speed: float = 2):
        self.amplitude = amplitude
        self.frequency = frequency
        self.speed = speed

    def apply(self, frame, time):
        arr = np.array(frame)
        h, w = arr.shape[:2]
        result = np.zeros_like(arr)
        for y in range(h):
            offset = int(self.amplitude * math.sin(2 * math.pi * self.frequency * y / h + time * self.speed))
            result[y] = np.roll(arr[y], offset, axis=0)
        return PILImage.fromarray(result, frame.mode)


class Twirl(DistortEffect):
    """Twirl/spiral distortion."""
    def __init__(self, strength: float = 2, center: Tuple[float, float] = (0.5, 0.5)):
        self.strength = strength
        self.center = center

    def apply(self, frame, time):
        arr = np.array(frame)
        h, w = arr.shape[:2]
        cx, cy = int(self.center[0] * w), int(self.center[1] * h)
        Y, X = np.ogrid[:h, :w]
        dx, dy = X - cx, Y - cy
        dist = np.sqrt(dx**2 + dy**2) + 1
        angle = self.strength * np.exp(-dist / (min(w, h) * 0.3))
        cos_a, sin_a = np.cos(angle), np.sin(angle)
        new_x = np.clip(cx + dx * cos_a - dy * sin_a, 0, w - 1).astype(int)
        new_y = np.clip(cy + dx * sin_a + dy * cos_a, 0, h - 1).astype(int)
        result = arr[new_y, new_x]
        return PILImage.fromarray(result, frame.mode)


class Fisheye(DistortEffect):
    """Fisheye lens distortion."""
    def __init__(self, strength: float = 0.5):
        self.strength = strength

    def apply(self, frame, time):
        arr = np.array(frame)
        h, w = arr.shape[:2]
        Y, X = np.ogrid[:h, :w]
        cx, cy = w / 2, h / 2
        r = min(w, h) / 2
        dx, dy = (X - cx) / r, (Y - cy) / r
        dist = np.sqrt(dx**2 + dy**2)
        factor = 1 + self.strength * dist**2
        new_x = np.clip(cx + dx * factor * r, 0, w - 1).astype(int)
        new_y = np.clip(cy + dy * factor * r, 0, h - 1).astype(int)
        result = arr[new_y, new_x]
        return PILImage.fromarray(result, frame.mode)


class Pixelate(DistortEffect):
    """Pixelation effect."""
    def __init__(self, block_size: int = 10):
        self.block_size = block_size

    def apply(self, frame, time):
        w, h = frame.size
        bs = max(1, self.block_size)
        small = frame.resize((max(1, w // bs), max(1, h // bs)), PILImage.NEAREST)
        return small.resize((w, h), PILImage.NEAREST)


class Glitch(DistortEffect):
    """Glitch effect with RGB split and scanlines."""
    def __init__(self, intensity: float = 0.5, seed: int = 42):
        self.intensity = intensity
        self.seed = seed

    def apply(self, frame, time):
        arr = np.array(frame.convert("RGBA"), dtype=np.float32)
        h, w = arr.shape[:2]
        rng = random.Random(self.seed + int(time * 10))

        # Horizontal slice displacement
        num_slices = int(5 + self.intensity * 20)
        for _ in range(num_slices):
            y = rng.randint(0, h - 1)
            sh = rng.randint(3, max(4, int(30 * self.intensity)))
            offset = rng.randint(int(-20 * self.intensity), int(20 * self.intensity))
            y_end = min(y + sh, h)
            arr[y:y_end] = np.roll(arr[y:y_end], offset, axis=1)

        # RGB channel shift
        shift = int(self.intensity * 10)
        if shift > 0:
            arr[:, shift:, 0] = arr[:, :w - shift, 0]
            arr[:, :w - shift, 2] = arr[:, shift:, 2]

        # Scanlines
        for y in range(0, h, 3):
            arr[y, :, 3] *= 0.85

        return PILImage.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")


class ChromaticAberration(DistortEffect):
    """Chromatic aberration — RGB channel offset."""
    def __init__(self, offset: int = 5):
        self.offset = offset

    def apply(self, frame, time):
        arr = np.array(frame.convert("RGBA"))
        h, w = arr.shape[:2]
        result = arr.copy()
        result[:, self.offset:, 0] = arr[:, :w - self.offset, 0]  # Red shift right
        result[:, :w - self.offset, 2] = arr[:, self.offset:, 2]  # Blue shift left
        return PILImage.fromarray(result, "RGBA")


class Noise(DistortEffect):
    """Random noise overlay."""
    def __init__(self, amount: float = 0.1, seed: int = 42):
        self.amount = amount
        self.seed = seed

    def apply(self, frame, time):
        arr = np.array(frame, dtype=np.float32)
        rng = np.random.RandomState(self.seed + int(time * 100))
        noise = rng.normal(0, self.amount * 255, arr.shape)
        result = np.clip(arr + noise, 0, 255)
        return PILImage.fromarray(result.astype(np.uint8), frame.mode)


class Grain(DistortEffect):
    """Film grain effect."""
    def __init__(self, amount: float = 0.05, seed: int = 42):
        self.amount = amount
        self.seed = seed

    def apply(self, frame, time):
        arr = np.array(frame, dtype=np.float32)
        rng = np.random.RandomState(self.seed + int(time * 30))
        grain = rng.normal(0, self.amount * 255, arr.shape[:2])
        for c in range(min(3, arr.shape[2])):
            arr[:, :, c] += grain
        return PILImage.fromarray(np.clip(arr, 0, 255).astype(np.uint8), frame.mode)
