"""Audio visualizer — waveform, spectrum, circular viz."""

from __future__ import annotations

import math
from typing import Optional, Tuple, List

import numpy as np
from PIL import Image as PILImage, ImageDraw

from pymotion.core.element import Element


class AudioVisualizer(Element):
    """Audio visualization — waveform, spectrum bars, circular visualization.

    Can be driven by audio data or simulated for visual effect.
    """

    STYLES = {"waveform", "bars", "circular", "dot", "mirror_bars"}

    def __init__(
        self,
        audio_path: str = "",
        style: str = "bars",
        num_bars: int = 32,
        color: Tuple = (0, 200, 255, 255),
        bg_color: Tuple = (0, 0, 0, 0),
        min_height: float = 2,
        max_height: float = 200,
        smoothing: float = 0.3,
        x: float = 0,
        y: float = 0,
        width: float = 800,
        height: float = 300,
        anchor: str = "top-left",
        z_index: int = 0,
        name: str = "",
        **kwargs,
    ):
        super().__init__(x=x, y=y, width=width, height=height, anchor=anchor, z_index=z_index, name=name, **kwargs)
        self._audio_path = audio_path
        self._style = style
        self._num_bars = num_bars
        self._color = color
        self._bg_color = bg_color
        self._min_height = min_height
        self._max_height = max_height
        self._smoothing = smoothing
        self._prev_heights: Optional[np.ndarray] = None
        self._audio_data: Optional[np.ndarray] = None
        self._sample_rate: int = 44100

        if audio_path:
            self._load_audio()

    def _load_audio(self):
        """Load audio data for visualization."""
        try:
            import subprocess
            cmd = [
                "ffmpeg", "-i", self._audio_path,
                "-f", "f32le", "-acodec", "pcm_f32le",
                "-ac", "1", "-ar", str(self._sample_rate),
                "-",
            ]
            result = subprocess.run(cmd, capture_output=True, timeout=30)
            if result.returncode == 0:
                self._audio_data = np.frombuffer(result.stdout, dtype=np.float32)
        except Exception:
            pass

    def _get_frequencies(self, time: float, num_bars: int) -> np.ndarray:
        """Get frequency data at the given time."""
        if self._audio_data is not None:
            sample_idx = int(time * self._sample_rate)
            chunk_size = self._sample_rate // 30  # ~30fps analysis
            start = max(0, sample_idx - chunk_size // 2)
            end = min(len(self._audio_data), start + chunk_size)
            chunk = self._audio_data[start:end]

            if len(chunk) > 0:
                fft = np.abs(np.fft.rfft(chunk))
                # Resample to num_bars
                if len(fft) >= num_bars:
                    step = len(fft) // num_bars
                    bars = np.array([np.mean(fft[i * step:(i + 1) * step]) for i in range(num_bars)])
                else:
                    bars = np.interp(np.linspace(0, len(fft) - 1, num_bars), np.arange(len(fft)), fft)
                return bars / (np.max(bars) + 1e-6)

        # Simulated fallback — music-like pattern
        t = time
        bars = np.zeros(num_bars)
        for i in range(num_bars):
            freq = (i + 1) / num_bars
            bars[i] = (
                0.3 * math.sin(t * 2 + i * 0.3) +
                0.2 * math.sin(t * 3.7 + i * 0.7) +
                0.15 * math.sin(t * 1.3 + i * 1.1) +
                0.35
            )
            bars[i] *= (1 - freq * 0.5)  # Bass heavier
        return np.clip(bars, 0, 1)

    def _render_content(self, time: float, size: Tuple[int, int]) -> Optional[PILImage.Image]:
        w, h = size
        canvas = PILImage.new("RGBA", (w, h), self._bg_color)
        draw = ImageDraw.Draw(canvas)

        bars = self._get_frequencies(time, self._num_bars)

        # Smooth
        if self._prev_heights is not None:
            bars = self._prev_heights * self._smoothing + bars * (1 - self._smoothing)
        self._prev_heights = bars.copy()

        if self._style == "bars":
            self._draw_bars(draw, bars, w, h)
        elif self._style == "waveform":
            self._draw_waveform(draw, bars, w, h)
        elif self._style == "circular":
            self._draw_circular(draw, bars, w, h)
        elif self._style == "dot":
            self._draw_dot(draw, bars, w, h)
        elif self._style == "mirror_bars":
            self._draw_mirror_bars(draw, bars, w, h)

        return canvas

    def _draw_bars(self, draw, bars, w, h):
        bar_w = w / len(bars) * 0.8
        gap = w / len(bars) * 0.2
        for i, val in enumerate(bars):
            bar_h = max(self._min_height, val * self._max_height)
            x = i * (bar_w + gap) + gap / 2
            y = h - bar_h
            color = (*self._color[:3], int(self._color[3] * (0.5 + val * 0.5)))
            draw.rectangle([x, y, x + bar_w, h], fill=color)

    def _draw_waveform(self, draw, bars, w, h):
        points = []
        for i, val in enumerate(bars):
            x = i / max(1, len(bars) - 1) * w
            y = h / 2 - val * self._max_height / 2
            points.append((x, y))
        if len(points) > 1:
            draw.line(points, fill=self._color, width=3)
            # Mirror
            mirror = [(x, h - y + h / 2) for x, y in points]
            mirror_color = (*self._color[:3], self._color[3] // 2)
            draw.line(mirror, fill=mirror_color, width=2)

    def _draw_circular(self, draw, bars, w, h):
        cx, cy = w / 2, h / 2
        base_r = min(w, h) / 4
        for i, val in enumerate(bars):
            angle = 2 * math.pi * i / len(bars)
            r = base_r + val * self._max_height / 2
            x = cx + r * math.cos(angle)
            y = cy + r * math.sin(angle)
            x2 = cx + base_r * math.cos(angle)
            y2 = cy + base_r * math.sin(angle)
            draw.line([(x2, y2), (x, y)], fill=self._color, width=3)
            draw.ellipse([x - 3, y - 3, x + 3, y + 3], fill=self._color)

    def _draw_dot(self, draw, bars, w, h):
        for i, val in enumerate(bars):
            x = i / max(1, len(bars) - 1) * w
            y = h - val * self._max_height
            r = 3 + val * 8
            draw.ellipse([x - r, y - r, x + r, y + r], fill=self._color)

    def _draw_mirror_bars(self, draw, bars, w, h):
        bar_w = w / len(bars) * 0.8
        gap = w / len(bars) * 0.2
        mid = h / 2
        for i, val in enumerate(bars):
            bar_h = max(self._min_height, val * self._max_height / 2)
            x = i * (bar_w + gap) + gap / 2
            color = (*self._color[:3], int(self._color[3] * (0.5 + val * 0.5)))
            draw.rectangle([x, mid - bar_h, x + bar_w, mid + bar_h], fill=color)

    def __repr__(self) -> str:
        return f"AudioVisualizer(style={self._style!r}, bars={self._num_bars})"
