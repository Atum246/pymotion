"""Virtual camera system for dynamic viewpoints."""

from __future__ import annotations

import math
import random
from typing import Optional, Tuple

from pymotion.core.keyframe import AnimatedProperty
from pymotion.easing import Easing


class Camera:
    """Virtual camera for controlling viewpoint, zoom, and movement.

    Supports pan, tilt, zoom, dolly, shake, and follow behaviors.
    """

    def __init__(
        self,
        x: float = 0,
        y: float = 0,
        zoom: float = 1.0,
        rotation: float = 0,
        name: str = "camera",
    ):
        self.name = name
        self.x = AnimatedProperty(x, "camera_x")
        self.y = AnimatedProperty(y, "camera_y")
        self.zoom = AnimatedProperty(zoom, "camera_zoom")
        self.rotation = AnimatedProperty(rotation, "camera_rotation")

        # Depth of field
        self.dof_enabled: bool = False
        self.focal_distance: float = 0
        self.aperture: float = 2.8

        # Shake
        self._shake_intensity: float = 0
        self._shake_frequency: float = 10
        self._shake_seed: int = 42

        # Follow
        self._follow_target: Optional[str] = None
        self._follow_smoothing: float = 0.1

        # Camera presets
        self._preset: Optional[str] = None

    def set_position(self, x: float, y: float) -> Camera:
        self.x.set(x)
        self.y.set(y)
        return self

    def set_zoom(self, zoom: float) -> Camera:
        self.zoom.set(zoom)
        return self

    def set_rotation(self, degrees: float) -> Camera:
        self.rotation.set(degrees)
        return self

    def enable_dof(self, focal_distance: float = 0, aperture: float = 2.8) -> Camera:
        self.dof_enabled = True
        self.focal_distance = focal_distance
        self.aperture = aperture
        return self

    def set_shake(self, intensity: float = 5.0, frequency: float = 10.0, seed: int = 42) -> Camera:
        """Enable camera shake."""
        self._shake_intensity = intensity
        self._shake_frequency = frequency
        self._shake_seed = seed
        return self

    def follow(self, target_name: str, smoothing: float = 0.1) -> Camera:
        """Follow a named element."""
        self._follow_target = target_name
        self._follow_smoothing = smoothing
        return self

    def set_preset(self, preset: str) -> Camera:
        """Apply a camera preset: steady, handheld, crane, drone, dolly."""
        self._preset = preset
        if preset == "handheld":
            self.set_shake(intensity=3, frequency=8)
        elif preset == "crane":
            self._preset = "crane"
        elif preset == "drone":
            self.set_shake(intensity=1, frequency=3)
        elif preset == "dolly":
            self._preset = "dolly"
        return self

    def get_transform(self, time: float, canvas_size: Tuple[int, int]) -> dict:
        """Get the camera transform at a given time.

        Returns dict with: offset_x, offset_y, zoom, rotation
        """
        cx = self.x.at(time)
        cy = self.y.at(time)
        zoom = self.zoom.at(time)
        rot = self.rotation.at(time)

        # Apply shake
        if self._shake_intensity > 0:
            t_seed = self._shake_seed + int(time * self._shake_frequency * 1000)
            rng = random.Random(t_seed)
            shake_x = rng.uniform(-self._shake_intensity, self._shake_intensity)
            shake_y = rng.uniform(-self._shake_intensity, self._shake_intensity)
            cx += shake_x
            cy += shake_y

        # Apply preset behaviors
        if self._preset == "crane":
            # Slow vertical movement
            cy += math.sin(time * 0.5) * 50

        cw, ch = canvas_size
        offset_x = -cx + cw / 2
        offset_y = -cy + ch / 2

        return {
            "offset_x": offset_x,
            "offset_y": offset_y,
            "zoom": zoom,
            "rotation": rot,
            "center_x": cx,
            "center_y": cy,
        }

    def apply_to_frame(self, frame, time: float):
        """Apply camera transform to a PIL Image."""
        from PIL import Image as PILImage

        w, h = frame.size
        transform = self.get_transform(time, (w, h))

        zoom = transform["zoom"]
        rot = transform["rotation"]

        # Apply zoom
        if zoom != 1.0:
            new_w = int(w * zoom)
            new_h = int(h * zoom)
            frame = frame.resize((new_w, new_h), PILImage.LANCZOS)
            # Center crop
            left = (new_w - w) // 2
            top = (new_h - h) // 2
            frame = frame.crop((left, top, left + w, top + h))

        # Apply rotation
        if rot != 0:
            frame = frame.rotate(-rot, resample=PILImage.BICUBIC, expand=False, center=(w // 2, h // 2))

        # Apply pan/tilt (offset)
        offset_x = int(transform["offset_x"])
        offset_y = int(transform["offset_y"])
        if offset_x != 0 or offset_y != 0:
            result = PILImage.new("RGBA", (w, h), (0, 0, 0, 0))
            result.paste(frame, (offset_x, offset_y))
            frame = result

        return frame

    def __repr__(self) -> str:
        return f"Camera(name={self.name!r}, pos=({self.x._static_value}, {self.y._static_value}), zoom={self.zoom._static_value})"
