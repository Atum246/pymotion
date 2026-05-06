"""Base Element — the fundamental building block of all visual objects."""

from __future__ import annotations

import copy
import uuid
from typing import Any, Callable, Dict, List, Optional, Tuple, Union

from PIL import Image as PILImage, ImageDraw

from pymotion.core.keyframe import AnimatedProperty


class Element:
    """Base class for all visual elements in PyMotion.

    Every visual object (text, shape, image, chart, etc.) inherits from Element.
    Provides position, size, rotation, opacity, anchor, and effect management.
    """

    def __init__(
        self,
        x: float = 0,
        y: float = 0,
        width: float = 0,
        height: float = 0,
        anchor: str = "top-left",
        z_index: int = 0,
        name: str = "",
        visible: bool = True,
        locked: bool = False,
        opacity: float = 1.0,
        rotation: float = 0,
        scale_x: float = 1.0,
        scale_y: float = 1.0,
        skew_x: float = 0,
        skew_y: float = 0,
        blend_mode: str = "normal",
    ):
        self.id: str = str(uuid.uuid4())[:8]
        self.name = name or f"element_{self.id}"

        # Position & transform properties (animated)
        self.x = AnimatedProperty(x, "x")
        self.y = AnimatedProperty(y, "y")
        self.width = AnimatedProperty(width, "width")
        self.height = AnimatedProperty(height, "height")
        self.opacity = AnimatedProperty(opacity, "opacity")
        self.rotation = AnimatedProperty(rotation, "rotation")
        self.scale_x = AnimatedProperty(scale_x, "scale_x")
        self.scale_y = AnimatedProperty(scale_y, "scale_y")
        self.skew_x = AnimatedProperty(skew_x, "skew_x")
        self.skew_y = AnimatedProperty(skew_y, "skew_y")

        # Static properties
        self.anchor: str = anchor
        self.z_index: int = z_index
        self.visible: bool = visible
        self.locked: bool = locked
        self.blend_mode: str = blend_mode

        # Effects & masks
        self._effects: List[Any] = []
        self._masks: List[Any] = []
        self._filters: List[Any] = []

        # Parent & children
        self._parent: Optional[Element] = None
        self._children: List[Element] = []

        # Timing
        self._start_time: float = 0
        self._end_time: Optional[float] = None
        self._duration: Optional[float] = None

        # Cache
        self._cached_frame: Optional[PILImage.Image] = None
        self._cache_time: float = -1

        # Custom data
        self.metadata: Dict[str, Any] = {}
        self.tags: List[str] = []

    # ── Timing ──────────────────────────────────────────────

    def set_timing(self, start: float = 0, end: Optional[float] = None, duration: Optional[float] = None) -> Element:
        """Set when this element appears and disappears."""
        self._start_time = start
        self._end_time = end
        self._duration = duration
        return self

    @property
    def start_time(self) -> float:
        return self._start_time

    @property
    def end_time(self) -> Optional[float]:
        return self._end_time

    def is_visible_at(self, time: float) -> bool:
        """Check if element should be visible at given time."""
        if not self.visible:
            return False
        if time < self._start_time:
            return False
        if self._end_time is not None and time > self._end_time:
            return False
        return True

    # ── Position & Transform ────────────────────────────────

    def set_position(self, x: float, y: float) -> Element:
        self.x.set(x)
        self.y.set(y)
        return self

    def set_size(self, width: float, height: float) -> Element:
        self.width.set(width)
        self.height.set(height)
        return self

    def set_anchor(self, anchor: str) -> Element:
        """Set anchor point: top-left, top-center, top-right, center-left, center, center-right, bottom-left, bottom-center, bottom-right."""
        self.anchor = anchor
        return self

    def set_opacity(self, opacity: float) -> Element:
        self.opacity.set(opacity)
        return self

    def set_rotation(self, degrees: float) -> Element:
        self.rotation.set(degrees)
        return self

    def set_scale(self, sx: float, sy: Optional[float] = None) -> Element:
        self.scale_x.set(sx)
        self.scale_y.set(sy if sy is not None else sx)
        return self

    def set_blend_mode(self, mode: str) -> Element:
        """Set blend mode: normal, multiply, screen, overlay, dodge, burn, etc."""
        self.blend_mode = mode
        return self

    def get_position(self, time: float) -> Tuple[float, float]:
        return (self.x.at(time), self.y.at(time))

    def get_size(self, time: float) -> Tuple[float, float]:
        return (self.width.at(time), self.height.at(time))

    def get_anchor_offset(self, time: float) -> Tuple[float, float]:
        """Get pixel offset for the anchor point."""
        w, h = self.get_size(time)
        offsets = {
            "top-left": (0, 0),
            "top-center": (w / 2, 0),
            "top-right": (w, 0),
            "center-left": (0, h / 2),
            "center": (w / 2, h / 2),
            "center-right": (w, h / 2),
            "bottom-left": (0, h),
            "bottom-center": (w / 2, h),
            "bottom-right": (w, h),
        }
        return offsets.get(self.anchor, (0, 0))

    # ── Effects ─────────────────────────────────────────────

    def add_effect(self, effect: Any) -> Element:
        """Add a visual effect (blur, glow, shadow, etc.)."""
        self._effects.append(effect)
        return self

    def remove_effect(self, effect_type: type) -> Element:
        """Remove all effects of a given type."""
        self._effects = [e for e in self._effects if not isinstance(e, effect_type)]
        return self

    def add_mask(self, mask: Any) -> Element:
        """Add a mask to this element."""
        self._masks.append(mask)
        return self

    def add_filter(self, filter_obj: Any) -> Element:
        """Add a color filter."""
        self._filters.append(filter_obj)
        return self

    # ── Children (for Groups) ───────────────────────────────

    def add_child(self, child: Element) -> Element:
        """Add a child element."""
        child._parent = self
        self._children.append(child)
        self._children.sort(key=lambda c: c.z_index)
        return self

    def remove_child(self, child: Element) -> Element:
        """Remove a child element."""
        if child in self._children:
            self._children.remove(child)
            child._parent = None
        return self

    @property
    def children(self) -> List[Element]:
        return list(self._children)

    # ── Rendering ───────────────────────────────────────────

    def render(self, time: float, canvas: Optional[PILImage.Image] = None) -> PILImage.Image:
        """Render this element at the given time. Returns RGBA image.

        Subclasses should override _render_content() for custom drawing.
        """
        if not self.is_visible_at(time):
            return PILImage.new("RGBA", (1, 1), (0, 0, 0, 0))

        w, h = self.get_size(time)
        w, h = max(1, int(w)), max(1, int(h))

        # Create frame
        frame = PILImage.new("RGBA", (w, h), (0, 0, 0, 0))

        # Render content
        content = self._render_content(time, (w, h))
        if content is not None:
            frame.paste(content, (0, 0), content if content.mode == "RGBA" else None)

        # Render children
        for child in self._children:
            if child.is_visible_at(time):
                child_frame = child.render(time)
                cx, cy = child.get_position(time)
                ax, ay = child.get_anchor_offset(time)
                px = int(cx - ax)
                py = int(cy - ay)
                if child_frame.mode == "RGBA":
                    frame.paste(child_frame, (px, py), child_frame)
                else:
                    frame.paste(child_frame, (px, py))

        # Apply effects
        frame = self._apply_effects(frame, time)

        # Apply opacity
        opacity = self.opacity.at(time)
        if opacity < 1.0:
            frame = self._apply_opacity(frame, opacity)

        # Apply rotation
        rot = self.rotation.at(time)
        if rot != 0:
            frame = frame.rotate(-rot, resample=PILImage.BICUBIC, expand=True, center=(w // 2, h // 2))

        # Apply scale
        sx = self.scale_x.at(time)
        sy = self.scale_y.at(time)
        if sx != 1.0 or sy != 1.0:
            new_w = max(1, int(w * sx))
            new_h = max(1, int(h * sy))
            frame = frame.resize((new_w, new_h), PILImage.LANCZOS)

        return frame

    def _render_content(self, time: float, size: Tuple[int, int]) -> Optional[PILImage.Image]:
        """Override in subclasses to draw custom content."""
        return None

    def _apply_effects(self, frame: PILImage.Image, time: float) -> PILImage.Image:
        """Apply all effects to the frame."""
        for effect in self._effects:
            frame = effect.apply(frame, time)
        for filt in self._filters:
            frame = filt.apply(frame, time)
        for mask in self._masks:
            frame = mask.apply(frame, time)
        return frame

    @staticmethod
    def _apply_opacity(frame: PILImage.Image, opacity: float) -> PILImage.Image:
        """Apply opacity to an RGBA frame."""
        if frame.mode != "RGBA":
            frame = frame.convert("RGBA")
        r, g, b, a = frame.split()
        a = a.point(lambda x: int(x * opacity))
        frame.putalpha(a)
        return frame

    # ── Utility ─────────────────────────────────────────────

    def copy(self) -> Element:
        """Deep copy this element."""
        return copy.deepcopy(self)

    def get_absolute_position(self, time: float) -> Tuple[float, float]:
        """Get absolute position including all parent transforms."""
        x, y = self.get_position(time)
        if self._parent:
            px, py = self._parent.get_absolute_position(time)
            return (px + x, py + y)
        return (x, y)

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(name={self.name!r}, pos=({self.x._static_value}, {self.y._static_value}))"

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass
