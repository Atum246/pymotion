"""VideoClip component — embed video clips within scenes."""

from __future__ import annotations

import os
import subprocess
from typing import Optional, Tuple

from PIL import Image as PILImage

from pymotion.core.element import Element


class VideoClip(Element):
    """Video clip element — embed video files as elements within scenes.

    Extracts frames from video files using FFmpeg.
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
        start_at: float = 0,
        end_at: Optional[float] = None,
        speed: float = 1.0,
        loop: bool = False,
        muted: bool = True,
        fit: str = "cover",
        **kwargs,
    ):
        super().__init__(x=x, y=y, width=width, height=height, anchor=anchor, z_index=z_index, name=name, **kwargs)
        self._source = source
        self._start_at = start_at
        self._end_at = end_at
        self._speed = speed
        self._loop = loop
        self._muted = muted
        self._fit = fit
        self._cache: dict = {}

    def _get_frame(self, time: float) -> Optional[PILImage.Image]:
        """Extract a single frame from the video at the given time."""
        adjusted_time = self._start_at + (time * self._speed)
        if self._end_at and adjusted_time > self._end_at:
            if self._loop:
                duration = self._end_at - self._start_at
                adjusted_time = self._start_at + (adjusted_time - self._start_at) % duration
            else:
                return None

        cache_key = round(adjusted_time, 2)
        if cache_key in self._cache:
            return self._cache[cache_key]

        try:
            import shutil
            ffmpeg = shutil.which("ffmpeg")
            if not ffmpeg:
                return None

            cmd = [
                ffmpeg, "-ss", str(adjusted_time),
                "-i", self._source,
                "-vframes", "1",
                "-f", "rawvideo",
                "-pix_fmt", "rgba",
                "-",
            ]
            result = subprocess.run(cmd, capture_output=True, timeout=10)
            if result.returncode != 0:
                return None

            # Get video dimensions
            probe_cmd = [ffmpeg, "-i", self._source]
            probe = subprocess.run(probe_cmd, capture_output=True, text=True, timeout=5)
            w, h = 1920, 1080
            for line in probe.stderr.split("\n"):
                if "Video:" in line:
                    import re
                    match = re.search(r'(\d{2,5})x(\d{2,5})', line)
                    if match:
                        w, h = int(match.group(1)), int(match.group(2))
                    break

            frame = PILImage.frombytes("RGBA", (w, h), result.stdout)
            self._cache[cache_key] = frame
            return frame
        except Exception:
            return None

    def _render_content(self, time: float, size: Tuple[int, int]) -> Optional[PILImage.Image]:
        frame = self._get_frame(time)
        if frame is None:
            return PILImage.new("RGBA", (int(size[0]), int(size[1])), (0, 0, 0, 0))

        w, h = size
        fw, fh = frame.size

        if self._fit == "cover":
            scale = max(w / fw, h / fh)
            new_w, new_h = int(fw * scale), int(fh * scale)
            frame = frame.resize((new_w, new_h), PILImage.LANCZOS)
            left = (new_w - int(w)) // 2
            top = (new_h - int(h)) // 2
            frame = frame.crop((left, top, left + int(w), top + int(h)))
        elif self._fit == "contain":
            scale = min(w / fw, h / fh)
            new_w, new_h = int(fw * scale), int(fh * scale)
            frame = frame.resize((new_w, new_h), PILImage.LANCZOS)
            canvas = PILImage.new("RGBA", (int(w), int(h)), (0, 0, 0, 0))
            canvas.paste(frame, ((int(w) - new_w) // 2, (int(h) - new_h) // 2))
            frame = canvas
        else:
            frame = frame.resize((int(w), int(h)), PILImage.LANCZOS)

        return frame

    def __repr__(self) -> str:
        return f"VideoClip({self._source!r})"
