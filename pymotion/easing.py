"""Easing functions for animations."""

from __future__ import annotations

import math
from typing import Callable, Dict


class Easing:
    """Collection of 30+ easing functions."""

    _registry: Dict[str, Callable[[float], float]] = {}

    @classmethod
    def get(cls, name: str) -> Callable[[float], float]:
        """Get an easing function by name."""
        if name not in cls._registry:
            raise ValueError(f"Unknown easing: {name}. Available: {list(cls._registry.keys())}")
        return cls._registry[name]

    @classmethod
    def register(cls, name: str, fn: Callable[[float], float]) -> None:
        """Register a custom easing function."""
        cls._registry[name] = fn

    @staticmethod
    def _clamp(t: float) -> float:
        return max(0.0, min(1.0, t))

    # ── Linear ──────────────────────────────────────────────
    @staticmethod
    def linear(t: float) -> float:
        return t

    # ── Sine ────────────────────────────────────────────────
    @staticmethod
    def ease_in_sine(t: float) -> float:
        return 1 - math.cos((t * math.pi) / 2)

    @staticmethod
    def ease_out_sine(t: float) -> float:
        return math.sin((t * math.pi) / 2)

    @staticmethod
    def ease_in_out_sine(t: float) -> float:
        return -(math.cos(math.pi * t) - 1) / 2

    # ── Quad ────────────────────────────────────────────────
    @staticmethod
    def ease_in_quad(t: float) -> float:
        return t * t

    @staticmethod
    def ease_out_quad(t: float) -> float:
        return 1 - (1 - t) * (1 - t)

    @staticmethod
    def ease_in_out_quad(t: float) -> float:
        return 2 * t * t if t < 0.5 else 1 - (-2 * t + 2) ** 2 / 2

    # ── Cubic ───────────────────────────────────────────────
    @staticmethod
    def ease_in_cubic(t: float) -> float:
        return t ** 3

    @staticmethod
    def ease_out_cubic(t: float) -> float:
        return 1 - (1 - t) ** 3

    @staticmethod
    def ease_in_out_cubic(t: float) -> float:
        return 4 * t ** 3 if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2

    # ── Quart ───────────────────────────────────────────────
    @staticmethod
    def ease_in_quart(t: float) -> float:
        return t ** 4

    @staticmethod
    def ease_out_quart(t: float) -> float:
        return 1 - (1 - t) ** 4

    @staticmethod
    def ease_in_out_quart(t: float) -> float:
        return 8 * t ** 4 if t < 0.5 else 1 - (-2 * t + 2) ** 4 / 2

    # ── Quint ───────────────────────────────────────────────
    @staticmethod
    def ease_in_quint(t: float) -> float:
        return t ** 5

    @staticmethod
    def ease_out_quint(t: float) -> float:
        return 1 - (1 - t) ** 5

    @staticmethod
    def ease_in_out_quint(t: float) -> float:
        return 16 * t ** 5 if t < 0.5 else 1 - (-2 * t + 2) ** 5 / 2

    # ── Expo ────────────────────────────────────────────────
    @staticmethod
    def ease_in_expo(t: float) -> float:
        return 0 if t == 0 else 2 ** (10 * t - 10)

    @staticmethod
    def ease_out_expo(t: float) -> float:
        return 1 if t == 1 else 1 - 2 ** (-10 * t)

    @staticmethod
    def ease_in_out_expo(t: float) -> float:
        if t == 0:
            return 0
        if t == 1:
            return 1
        return 2 ** (20 * t - 10) / 2 if t < 0.5 else (2 - 2 ** (-20 * t + 10)) / 2

    # ── Circ ────────────────────────────────────────────────
    @staticmethod
    def ease_in_circ(t: float) -> float:
        return 1 - math.sqrt(1 - t ** 2)

    @staticmethod
    def ease_out_circ(t: float) -> float:
        return math.sqrt(1 - (t - 1) ** 2)

    @staticmethod
    def ease_in_out_circ(t: float) -> float:
        return (1 - math.sqrt(1 - (2 * t) ** 2)) / 2 if t < 0.5 else (math.sqrt(1 - (-2 * t + 2) ** 2) + 1) / 2

    # ── Back ────────────────────────────────────────────────
    @staticmethod
    def ease_in_back(t: float) -> float:
        c1 = 1.70158
        c3 = c1 + 1
        return c3 * t ** 3 - c1 * t ** 2

    @staticmethod
    def ease_out_back(t: float) -> float:
        c1 = 1.70158
        c3 = c1 + 1
        return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2

    @staticmethod
    def ease_in_out_back(t: float) -> float:
        c1 = 1.70158
        c2 = c1 * 1.525
        return ((2 * t) ** 2 * ((c2 + 1) * 2 * t - c2)) / 2 if t < 0.5 \
            else ((2 * t - 2) ** 2 * ((c2 + 1) * (t * 2 - 2) + c2) + 2) / 2

    # ── Elastic ─────────────────────────────────────────────
    @staticmethod
    def ease_in_elastic(t: float) -> float:
        if t == 0:
            return 0
        if t == 1:
            return 1
        return -(2 ** (10 * t - 10)) * math.sin((10 * t - 10.75) * (2 * math.pi) / 3)

    @staticmethod
    def ease_out_elastic(t: float) -> float:
        if t == 0:
            return 0
        if t == 1:
            return 1
        return 2 ** (-10 * t) * math.sin((10 * t - 0.75) * (2 * math.pi) / 3) + 1

    @staticmethod
    def ease_in_out_elastic(t: float) -> float:
        if t == 0:
            return 0
        if t == 1:
            return 1
        if t < 0.5:
            return -(2 ** (20 * t - 10) * math.sin((20 * t - 11.125) * (2 * math.pi) / 4.5)) / 2
        return (2 ** (-20 * t + 10) * math.sin((20 * t - 11.125) * (2 * math.pi) / 4.5)) / 2 + 1

    # ── Bounce ──────────────────────────────────────────────
    @staticmethod
    def ease_out_bounce(t: float) -> float:
        n1 = 7.5625
        d1 = 2.75
        if t < 1 / d1:
            return n1 * t * t
        elif t < 2 / d1:
            t -= 1.5 / d1
            return n1 * t * t + 0.75
        elif t < 2.5 / d1:
            t -= 2.25 / d1
            return n1 * t * t + 0.9375
        else:
            t -= 2.625 / d1
            return n1 * t * t + 0.984375

    @staticmethod
    def ease_in_bounce(t: float) -> float:
        return 1 - Easing.ease_out_bounce(1 - t)

    @staticmethod
    def ease_in_out_bounce(t: float) -> float:
        if t < 0.5:
            return (1 - Easing.ease_out_bounce(1 - 2 * t)) / 2
        return (1 + Easing.ease_out_bounce(2 * t - 1)) / 2

    # ── Spring (physics-based) ──────────────────────────────
    @staticmethod
    def spring(t: float) -> float:
        """Damped spring oscillation."""
        return 1 - math.exp(-6 * t) * math.cos(8 * t * math.pi)

    @staticmethod
    def spring_bouncy(t: float) -> float:
        """Bouncier spring."""
        return 1 - math.exp(-4 * t) * math.cos(6 * t * math.pi)

    # ── Step ────────────────────────────────────────────────
    @staticmethod
    def step_start(t: float) -> float:
        return 0.0 if t < 1.0 else 1.0

    @staticmethod
    def step_end(t: float) -> float:
        return 0.0 if t <= 0.0 else 1.0

    @staticmethod
    def steps(n: int = 4) -> Callable[[float], float]:
        """Create a stepped easing with n steps."""
        def _steps(t: float) -> float:
            return math.floor(t * n) / n
        return _steps


# Auto-register all static methods
_easing_names = [
    "linear", "ease_in_sine", "ease_out_sine", "ease_in_out_sine",
    "ease_in_quad", "ease_out_quad", "ease_in_out_quad",
    "ease_in_cubic", "ease_out_cubic", "ease_in_out_cubic",
    "ease_in_quart", "ease_out_quart", "ease_in_out_quart",
    "ease_in_quint", "ease_out_quint", "ease_in_out_quint",
    "ease_in_expo", "ease_out_expo", "ease_in_out_expo",
    "ease_in_circ", "ease_out_circ", "ease_in_out_circ",
    "ease_in_back", "ease_out_back", "ease_in_out_back",
    "ease_in_elastic", "ease_out_elastic", "ease_in_out_elastic",
    "ease_out_bounce", "ease_in_bounce", "ease_in_out_bounce",
    "spring", "spring_bouncy", "step_start", "step_end",
]

for _name in _easing_names:
    Easing._registry[_name] = getattr(Easing, _name)
