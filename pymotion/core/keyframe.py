"""Animated property system — keyframe-driven property animation."""

from __future__ import annotations

import copy
from dataclasses import dataclass, field
from typing import Any, Callable, Optional, Union

import numpy as np

from pymotion.easing import Easing


@dataclass
class Keyframe:
    """A single keyframe at a point in time."""
    time: float
    value: Any
    easing: Union[str, Callable[[float], float]] = "linear"
    hold: bool = False

    def interpolate_to(self, other: Keyframe, t: float) -> Any:
        """Interpolate from this keyframe to another at normalized time t [0..1]."""
        if self.hold:
            return self.value
        eased_t = self._apply_easing(t)
        return self._lerp(self.value, other.value, eased_t)

    def _apply_easing(self, t: float) -> float:
        if callable(self.easing):
            return self.easing(t)
        return Easing.get(self.easing)(t)

    @staticmethod
    def _lerp(a: Any, b: Any, t: float) -> Any:
        if isinstance(a, (int, float)) and isinstance(b, (int, float)):
            return a + (b - a) * t
        if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
            result = tuple(Keyframe._lerp(ai, bi, t) for ai, bi in zip(a, b))
            return type(a)(result)
        if isinstance(a, np.ndarray) and isinstance(b, np.ndarray):
            return a + (b - a) * t
        if isinstance(a, str) and isinstance(b, str):
            return a  # strings don't interpolate, hold
        if isinstance(a, dict) and isinstance(b, dict):
            result = {}
            for key in set(a.keys()) | set(b.keys()):
                if key in a and key in b:
                    result[key] = Keyframe._lerp(a[key], b[key], t)
                elif key in a:
                    result[key] = a[key]
                else:
                    result[key] = b[key]
            return result
        return a


class KeyframeTrack:
    """A track of keyframes for a single property."""

    def __init__(self, default_value: Any = None):
        self.keyframes: list[Keyframe] = []
        self.default_value = default_value

    def add(self, time: float, value: Any, easing: str = "linear", hold: bool = False) -> KeyframeTrack:
        """Add a keyframe at the given time."""
        kf = Keyframe(time=time, value=value, easing=easing, hold=hold)
        self.keyframes.append(kf)
        self.keyframes.sort(key=lambda k: k.time)
        return self

    def at(self, time: float) -> Any:
        """Get the interpolated value at a given time."""
        if not self.keyframes:
            return self.default_value

        kfs = self.keyframes
        if time <= kfs[0].time:
            return kfs[0].value
        if time >= kfs[-1].time:
            return kfs[-1].value

        for i in range(len(kfs) - 1):
            if kfs[i].time <= time <= kfs[i + 1].time:
                duration = kfs[i + 1].time - kfs[i].time
                if duration == 0:
                    return kfs[i].value
                t = (time - kfs[i].time) / duration
                return kfs[i].interpolate_to(kfs[i + 1], t)

        return kfs[-1].value

    @property
    def start_time(self) -> float:
        return self.keyframes[0].time if self.keyframes else 0.0

    @property
    def end_time(self) -> float:
        return self.keyframes[-1].time if self.keyframes else 0.0

    def __len__(self) -> int:
        return len(self.keyframes)


class AnimatedProperty:
    """A property that can be static or animated via keyframes."""

    def __init__(self, value: Any = None, name: str = ""):
        self.name = name
        self._static_value = value
        self._track: Optional[KeyframeTrack] = None
        self._expression: Optional[Callable[[float], Any]] = None

    def set(self, value: Any) -> AnimatedProperty:
        """Set a static value."""
        self._static_value = value
        self._track = None
        self._expression = None
        return self

    def animate(self) -> KeyframeTrack:
        """Start keyframe animation. Returns the track for chaining."""
        if self._track is None:
            self._track = KeyframeTrack(default_value=self._static_value)
        return self._track

    def express(self, fn: Callable[[float], Any]) -> AnimatedProperty:
        """Set an expression-based animation (function of time)."""
        self._expression = fn
        return self

    def at(self, time: float) -> Any:
        """Get value at a given time."""
        if self._expression is not None:
            return self._expression(time)
        if self._track is not None:
            return self._track.at(time)
        return self._static_value

    @property
    def is_animated(self) -> bool:
        return self._track is not None or self._expression is not None

    @property
    def is_static(self) -> bool:
        return not self.is_animated

    def copy(self) -> AnimatedProperty:
        """Deep copy this property."""
        p = AnimatedProperty(value=copy.deepcopy(self._static_value), name=self.name)
        if self._track:
            p._track = copy.deepcopy(self._track)
        if self._expression:
            p._expression = self._expression
        return p

    def __repr__(self) -> str:
        if self.is_animated:
            return f"AnimatedProperty({self.name!r}, animated)"
        return f"AnimatedProperty({self.name!r}, {self._static_value!r})"
