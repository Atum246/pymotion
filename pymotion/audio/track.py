"""Audio track — load, mix, and manipulate audio."""

from __future__ import annotations

import os
from typing import Optional, Tuple


class AudioTrack:
    """Audio track — represents a single audio file or generated audio.

    Supports: MP3, WAV, OGG, FLAC, AAC
    Features: volume control, fade in/out, trim, loop, speed
    """

    def __init__(
        self,
        source: str = "",
        volume: float = 1.0,
        start_at: float = 0,
        trim_start: float = 0,
        trim_end: Optional[float] = None,
        fade_in: float = 0,
        fade_out: float = 0,
        speed: float = 1.0,
        loop: bool = False,
        name: str = "",
    ):
        self.file_path = source
        self.volume = volume
        self.start_at = start_at
        self.trim_start = trim_start
        self.trim_end = trim_end
        self.fade_in = fade_in
        self.fade_out = fade_out
        self.speed = speed
        self.loop = loop
        self.name = name

        # TTS options
        self._tts_text: Optional[str] = None
        self._tts_voice: str = "en-US-AriaNeural"
        self._tts_rate: str = "+0%"

    @classmethod
    def from_tts(
        cls,
        text: str,
        voice: str = "en-US-AriaNeural",
        rate: str = "+0%",
        volume: float = 1.0,
        **kwargs,
    ) -> AudioTrack:
        """Create audio from text-to-speech."""
        track = cls(**kwargs)
        track._tts_text = text
        track._tts_voice = voice
        track._tts_rate = rate
        track.volume = volume
        return track

    def generate_tts(self, output_path: str = "") -> str:
        """Generate TTS audio file."""
        if not self._tts_text:
            raise ValueError("No TTS text set")

        if not output_path:
            import tempfile
            output_path = os.path.join(tempfile.gettempdir(), f"pymotion_tts_{id(self)}.mp3")

        try:
            import edge_tts
            import asyncio

            async def _generate():
                communicate = edge_tts.Communicate(self._tts_text, self._tts_voice, rate=self._tts_rate)
                await communicate.save(output_path)

            asyncio.run(_generate())
            self.file_path = output_path
            return output_path
        except ImportError:
            raise ImportError("edge-tts is required for TTS. Install with: pip install edge-tts")

    def set_volume(self, volume: float) -> AudioTrack:
        self.volume = max(0, min(2, volume))
        return self

    def set_fade(self, fade_in: float = 0, fade_out: float = 0) -> AudioTrack:
        self.fade_in = fade_in
        self.fade_out = fade_out
        return self

    def set_trim(self, start: float = 0, end: Optional[float] = None) -> AudioTrack:
        self.trim_start = start
        self.trim_end = end
        return self

    def set_speed(self, speed: float) -> AudioTrack:
        self.speed = speed
        return self

    def get_duration(self) -> float:
        """Get audio duration in seconds."""
        if not self.file_path or not os.path.isfile(self.file_path):
            return 0
        try:
            import subprocess
            result = subprocess.run(
                ["ffprobe", "-v", "error", "-show_entries", "format=duration",
                 "-of", "default=noprint_wrappers=1:nokey=1", self.file_path],
                capture_output=True, text=True, timeout=5
            )
            return float(result.stdout.strip())
        except Exception:
            return 0

    def to_ffmpeg_args(self, input_index: int) -> list:
        """Generate FFmpeg arguments for this audio track."""
        args = []
        if self.trim_start > 0:
            args.extend(["-ss", str(self.trim_start)])
        if self.trim_end is not None:
            args.extend(["-to", str(self.trim_end)])

        filters = []
        if self.volume != 1.0:
            filters.append(f"volume={self.volume}")
        if self.speed != 1.0:
            filters.append(f"atempo={self.speed}")
        if self.fade_in > 0:
            filters.append(f"afade=t=in:st=0:d={self.fade_in}")
        if self.fade_out > 0:
            filters.append(f"afade=t=out:st={self.get_duration() - self.fade_out}:d={self.fade_out}")

        if filters:
            args.extend(["-af", ",".join(filters)])

        return args

    def __repr__(self) -> str:
        return f"AudioTrack({self.file_path!r}, volume={self.volume})"
