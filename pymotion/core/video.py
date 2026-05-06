"""Video — the main entry point for creating and rendering videos."""

from __future__ import annotations

import json
import os
import struct
import subprocess
import sys
import tempfile
import time as time_mod
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple, Union

import numpy as np
from PIL import Image as PILImage

from pymotion.core.scene import Scene
from pymotion.core.camera import Camera
from pymotion.core.transition import Transition
from pymotion.core.timeline import Timeline
from pymotion.audio.track import AudioTrack
from pymotion.themes import Theme, DarkTheme


@dataclass
class RenderConfig:
    """Configuration for video rendering."""
    codec: str = "h264"
    quality: str = "high"
    crf: int = 18
    bitrate: Optional[str] = None
    pixel_format: str = "yuv420p"
    preset: str = "medium"
    profile: str = "high"
    tune: Optional[str] = None
    threads: int = 0
    hwaccel: Optional[str] = None
    two_pass: bool = False
    output_format: Optional[str] = None
    audio_codec: str = "aac"
    audio_bitrate: str = "192k"
    audio_sample_rate: int = 44100
    faststart: bool = True
    metadata: Dict[str, str] = field(default_factory=dict)


class Video:
    """The main video class — create, compose, and render videos.

    Example:
        v = Video(1920, 1080, fps=30)
        s = v.add_scene(5)
        s.add(Text("Hello!", size=72))
        v.render("output.mp4")
    """

    # Codec to FFmpeg encoder mapping
    CODEC_MAP = {
        "h264": "libx264",
        "h265": "libx265",
        "hevc": "libx265",
        "vp9": "libvpx-vp9",
        "av1": "libaom-av1",
        "prores": "prores_ks",
        "gif": "gif",
        "webm": "libvpx-vp9",
        "mpeg4": "mpeg4",
    }

    # Quality to CRF mapping
    QUALITY_CRF = {
        "draft": 35,
        "standard": 23,
        "high": 18,
        "ultra": 15,
        "lossless": 0,
    }

    # Resolution presets
    RESOLUTIONS = {
        "480p": (854, 480),
        "720p": (1280, 720),
        "1080p": (1920, 1080),
        "2k": (2560, 1440),
        "4k": (3840, 2160),
        "8k": (7680, 4320),
        "vertical_720": (720, 1280),
        "vertical_1080": (1080, 1920),
        "square": (1080, 1080),
        "instagram": (1080, 1080),
        "tiktok": (1080, 1920),
        "youtube": (1920, 1080),
        "twitter": (1280, 720),
        "story": (1080, 1920),
    }

    def __init__(
        self,
        width: int = 1920,
        height: int = 1080,
        fps: float = 30,
        name: str = "",
        theme: Optional[Theme] = None,
        background: Tuple[int, int, int] = (0, 0, 0),
    ):
        self.width = width
        self.height = height
        self.fps = fps
        self.name = name
        self.theme = theme or DarkTheme()
        self.background = background

        self._scenes: List[Scene] = []
        self._global_audio: List[AudioTrack] = []
        self._global_camera: Optional[Camera] = None
        self._transitions: List[Optional[Transition]] = []  # Between scenes
        self._metadata: Dict[str, str] = {}
        self._timeline = Timeline(fps=fps)

        # Global elements (persist across all scenes)
        self._global_elements: List[Any] = []

    # ── Resolution Presets ──────────────────────────────────

    @classmethod
    def from_preset(cls, preset: str, fps: float = 30, **kwargs) -> Video:
        """Create a video from a resolution preset."""
        if preset not in cls.RESOLUTIONS:
            raise ValueError(f"Unknown preset: {preset}. Available: {list(cls.RESOLUTIONS.keys())}")
        w, h = cls.RESOLUTIONS[preset]
        return cls(width=w, height=h, fps=fps, **kwargs)

    # ── Scene Management ────────────────────────────────────

    def add_scene(
        self,
        duration: float = 5.0,
        name: str = "",
        background: Optional[Any] = None,
        transition: Optional[Transition] = None,
    ) -> Scene:
        """Add a new scene to the video."""
        scene = Scene(
            duration=duration,
            width=self.width,
            height=self.height,
            name=name or f"scene_{len(self._scenes)}",
        )
        if background is not None:
            scene.set_background(background)

        # Set transition between previous and this scene
        if transition is not None:
            self._transitions.append(transition)
        elif len(self._scenes) > 0:
            self._transitions.append(None)
        else:
            self._transitions.append(None)

        scene._time_offset = self.total_duration
        self._scenes.append(scene)
        self._timeline.set_duration(self.total_duration)
        return scene

    def insert_scene(self, index: int, scene: Scene) -> Video:
        """Insert a scene at a specific index."""
        scene._time_offset = sum(s.duration for s in self._scenes[:index])
        self._scenes.insert(index, scene)
        self._recalculate_offsets()
        return self

    def remove_scene(self, index: int) -> Video:
        """Remove a scene by index."""
        self._scenes.pop(index)
        if index < len(self._transitions):
            self._transitions.pop(index)
        self._recalculate_offsets()
        return self

    def get_scene(self, index: int) -> Scene:
        """Get a scene by index."""
        return self._scenes[index]

    @property
    def scene_count(self) -> int:
        return len(self._scenes)

    @property
    def total_duration(self) -> float:
        """Total video duration in seconds (including transitions)."""
        total = sum(s.duration for s in self._scenes)
        # Subtract transition overlap
        for t in self._transitions:
            if t is not None:
                total -= t.duration
        return max(0, total)

    @property
    def total_frames(self) -> int:
        return int(self.total_duration * self.fps)

    def _recalculate_offsets(self) -> None:
        """Recalculate time offsets for all scenes."""
        offset = 0
        for i, scene in enumerate(self._scenes):
            scene._time_offset = offset
            offset += scene.duration
            if i < len(self._transitions) and self._transitions[i] is not None:
                offset -= self._transitions[i].duration

    # ── Global Elements ─────────────────────────────────────

    def set_camera(self, camera: Camera) -> Video:
        """Set a global camera that applies to all scenes."""
        self._global_camera = camera
        return self

    def add_audio(self, audio: AudioTrack) -> Video:
        """Add a global audio track (plays across entire video)."""
        self._global_audio.append(audio)
        return self

    def add_global_element(self, element: Any) -> Video:
        """Add an element that appears in every scene."""
        self._global_elements.append(element)
        return self

    def set_metadata(self, key: str, value: str) -> Video:
        """Set video metadata (title, author, etc.)."""
        self._metadata[key] = value
        return self

    # ── Rendering ───────────────────────────────────────────

    def render(
        self,
        output_path: str,
        codec: str = "h264",
        quality: str = "high",
        progress_callback: Optional[Callable[[int, int], None]] = None,
        **kwargs,
    ) -> str:
        """Render the video to a file.

        Args:
            output_path: Output file path
            codec: Video codec (h264, h265, vp9, av1, prores, gif, webm)
            quality: Quality preset (draft, standard, high, ultra, lossless)
            progress_callback: Optional callback(current_frame, total_frames)
            **kwargs: Additional RenderConfig options

        Returns:
            Absolute path to rendered file
        """
        config = RenderConfig(codec=codec, quality=quality, **kwargs)
        output_path = os.path.abspath(output_path)
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

        total = self.total_frames
        if total == 0:
            raise ValueError("Video has no frames to render (no scenes added)")

        # Find FFmpeg
        ffmpeg = self._find_ffmpeg()

        # Build FFmpeg command
        cmd = self._build_ffmpeg_cmd(ffmpeg, output_path, config)

        # Start FFmpeg process
        proc = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

        try:
            frame_idx = 0
            for scene_idx, scene in enumerate(self._scenes):
                # Render transition from previous scene
                transition = self._transitions[scene_idx] if scene_idx < len(self._transitions) else None

                for local_frame in range(int(scene.duration * self.fps)):
                    local_time = local_frame / self.fps
                    global_time = scene._time_offset + local_time

                    # Render scene frame
                    frame = scene.render_frame(local_time)

                    # Add global elements
                    for elem in self._global_elements:
                        if hasattr(elem, 'render'):
                            elem_frame = elem.render(global_time)
                            if elem_frame.mode == "RGBA":
                                frame.alpha_composite(elem_frame)

                    # Apply global camera
                    if self._global_camera is not None:
                        frame = self._global_camera.apply_to_frame(frame, global_time)

                    # Handle transition
                    if transition and local_time < transition.duration and scene_idx > 0:
                        prev_scene = self._scenes[scene_idx - 1]
                        prev_local_time = prev_scene.duration - transition.duration + local_time
                        prev_frame = prev_scene.render_frame(max(0, prev_local_time))
                        frame = transition.apply(prev_frame, frame, local_time / transition.duration)

                    # Convert to RGB for encoding
                    if frame.mode == "RGBA":
                        rgb_frame = PILImage.new("RGB", frame.size, (0, 0, 0))
                        rgb_frame.paste(frame, mask=frame.split()[3])
                    else:
                        rgb_frame = frame.convert("RGB")

                    # Write frame to FFmpeg
                    proc.stdin.write(rgb_frame.tobytes())

                    frame_idx += 1
                    if progress_callback:
                        progress_callback(frame_idx, total)

            proc.stdin.close()
            proc.wait(timeout=120)

            if proc.returncode != 0:
                stderr = proc.stderr.read().decode() if proc.stderr else ""
                raise RuntimeError(f"FFmpeg render failed (code {proc.returncode}): {stderr}")

        except Exception:
            proc.kill()
            raise

        return output_path

    def render_frame(self, global_time: float) -> PILImage.Image:
        """Render a single frame at the given global time. Useful for preview."""
        # Find which scene this time falls in
        offset = 0
        for i, scene in enumerate(self._scenes):
            scene_end = offset + scene.duration
            # Account for transition overlap
            transition = self._transitions[i] if i < len(self._transitions) else None
            if transition and i > 0:
                offset -= transition.duration

            if offset <= global_time < scene_end:
                local_time = global_time - offset
                frame = scene.render_frame(local_time)

                # Add global elements
                for elem in self._global_elements:
                    if hasattr(elem, 'render'):
                        elem_frame = elem.render(global_time)
                        if elem_frame.mode == "RGBA":
                            frame.alpha_composite(elem_frame)

                if self._global_camera:
                    frame = self._global_camera.apply_to_frame(frame, global_time)

                return frame

            offset = scene_end

        # Return last frame if beyond duration
        if self._scenes:
            return self._scenes[-1].render_frame(self._scenes[-1].duration)
        return PILImage.new("RGBA", (self.width, self.height), (0, 0, 0, 255))

    def preview(self, time: float = 0) -> PILImage.Image:
        """Preview a single frame. Opens in default viewer if called with .show()."""
        return self.render_frame(time)

    # ── Batch Rendering ─────────────────────────────────────

    def render_variants(
        self,
        data: List[Dict[str, Any]],
        output_dir: str,
        template_fn: Optional[Callable[[Video, Dict[str, Any]], None]] = None,
        codec: str = "h264",
        quality: str = "high",
        parallel: int = 1,
        progress_callback: Optional[Callable[[int, int], None]] = None,
    ) -> List[str]:
        """Render multiple variants of the video from data.

        Args:
            data: List of data dicts, each producing one video
            output_dir: Directory to save videos
            template_fn: Function that modifies the video for each data item
            codec: Video codec
            quality: Quality preset
            parallel: Number of parallel renders
            progress_callback: Optional callback(completed, total)

        Returns:
            List of output file paths
        """
        import copy

        os.makedirs(output_dir, exist_ok=True)
        outputs = []

        def render_one(args):
            idx, item = args
            v = copy.deepcopy(self)
            if template_fn:
                template_fn(v, item)
            path = os.path.join(output_dir, f"variant_{idx:04d}.mp4")
            v.render(path, codec=codec, quality=quality)
            return path

        if parallel <= 1:
            for idx, item in enumerate(data):
                path = render_one((idx, item))
                outputs.append(path)
                if progress_callback:
                    progress_callback(idx + 1, len(data))
        else:
            with ProcessPoolExecutor(max_workers=parallel) as executor:
                results = list(executor.map(render_one, enumerate(data)))
                outputs = results

        return outputs

    # ── Export & Serialization ──────────────────────────────

    def to_json(self) -> str:
        """Export video configuration as JSON (for template sharing)."""
        data = {
            "version": "1.0.0",
            "width": self.width,
            "height": self.height,
            "fps": self.fps,
            "name": self.name,
            "metadata": self._metadata,
            "scene_count": self.scene_count,
            "total_duration": self.total_duration,
            "scenes": [
                {
                    "name": s.name,
                    "duration": s.duration,
                    "element_count": s.element_count,
                }
                for s in self._scenes
            ],
        }
        return json.dumps(data, indent=2)

    def save_template(self, path: str) -> str:
        """Save video as a reusable template."""
        data = self.to_json()
        with open(path, "w") as f:
            f.write(data)
        return os.path.abspath(path)

    # ── FFmpeg Helpers ──────────────────────────────────────

    @staticmethod
    def _find_ffmpeg() -> str:
        """Find FFmpeg binary. Checks PATH, then common locations."""
        # Check PATH
        import shutil
        ffmpeg = shutil.which("ffmpeg")
        if ffmpeg:
            return ffmpeg

        # Check common locations
        common_paths = [
            "/usr/bin/ffmpeg",
            "/usr/local/bin/ffmpeg",
            "/opt/homebrew/bin/ffmpeg",
            os.path.expanduser("~/.local/bin/ffmpeg"),
        ]
        for p in common_paths:
            if os.path.isfile(p) and os.access(p, os.X_OK):
                return p

        # Try to download bundled FFmpeg
        bundled = Video._get_bundled_ffmpeg()
        if bundled:
            return bundled

        raise FileNotFoundError(
            "FFmpeg not found. Install it via:\n"
            "  - Ubuntu/Debian: sudo apt install ffmpeg\n"
            "  - macOS: brew install ffmpeg\n"
            "  - Windows: download from ffmpeg.org\n"
            "  - Or: pip install pymotion[full] (includes auto-download)"
        )

    @staticmethod
    def _get_bundled_ffmpeg() -> Optional[str]:
        """Try to get or download a bundled FFmpeg."""
        try:
            import platform
            system = platform.system().lower()
            machine = platform.machine().lower()

            cache_dir = os.path.join(os.path.expanduser("~"), ".pymotion", "ffmpeg")
            if system == "windows":
                ffmpeg_path = os.path.join(cache_dir, "ffmpeg.exe")
            else:
                ffmpeg_path = os.path.join(cache_dir, "ffmpeg")

            if os.path.isfile(ffmpeg_path):
                return ffmpeg_path

            # Download using static-ffmpeg if available
            try:
                import static_ffmpeg
                static_ffmpeg.add_paths()
                import shutil
                ffmpeg = shutil.which("ffmpeg")
                if ffmpeg:
                    return ffmpeg
            except ImportError:
                pass

            return None
        except Exception:
            return None

    def _build_ffmpeg_cmd(self, ffmpeg: str, output: str, config: RenderConfig) -> list:
        """Build the FFmpeg command line."""
        encoder = self.CODEC_MAP.get(config.codec, config.codec)
        crf = config.crf if config.crf else self.QUALITY_CRF.get(config.quality, 18)

        cmd = [
            ffmpeg, "-y",
            "-f", "rawvideo",
            "-vcodec", "rawvideo",
            "-s", f"{self.width}x{self.height}",
            "-pix_fmt", "rgb24",
            "-r", str(self.fps),
            "-i", "pipe:0",
        ]

        # Add global audio tracks
        audio_inputs = []
        for audio in self._global_audio:
            if audio.file_path and os.path.isfile(audio.file_path):
                cmd.extend(["-i", audio.file_path])
                audio_inputs.append(len(audio_inputs) + 1)

        # Video encoding
        cmd.extend(["-c:v", encoder])

        if config.codec in ("gif",):
            cmd.extend(["-f", "gif"])
        elif config.codec == "prores":
            cmd.extend(["-profile:v", "3", "-vendor", "apl0"])
        elif config.codec in ("vp9", "webm"):
            cmd.extend(["-crf", str(crf), "-b:v", "0", "-deadline", "good", "-cpu-used", "2"])
        elif config.codec == "av1":
            cmd.extend(["-crf", str(crf), "-strict", "experimental"])
        else:
            cmd.extend(["-crf", str(crf), "-preset", config.preset, "-profile:v", config.profile])
            if config.tune:
                cmd.extend(["-tune", config.tune])

        if config.bitrate and config.codec not in ("vp9", "webm"):
            cmd.extend(["-b:v", config.bitrate])

        cmd.extend(["-pix_fmt", config.pixel_format])

        if config.threads > 0:
            cmd.extend(["-threads", str(config.threads)])

        # Audio encoding
        if audio_inputs:
            cmd.extend(["-c:a", config.audio_codec, "-b:a", config.audio_bitrate])
            if len(audio_inputs) > 1:
                # Mix multiple audio inputs
                filter_str = "".join(f"[{i}:a]" for i in audio_inputs)
                filter_str += f"amix=inputs={len(audio_inputs)}:duration=longest[aout]"
                cmd.extend(["-filter_complex", filter_str, "-map", "aout"])
        else:
            cmd.extend(["-an"])

        # Metadata
        for key, value in config.metadata.items():
            cmd.extend(["-metadata", f"{key}={value}"])

        if config.faststart and output.endswith(".mp4"):
            cmd.extend(["-movflags", "+faststart"])

        cmd.append(output)

        return cmd

    # ── Utility ─────────────────────────────────────────────

    @staticmethod
    def check_ffmpeg() -> dict:
        """Check FFmpeg availability and capabilities."""
        try:
            ffmpeg = Video._find_ffmpeg()
            result = subprocess.run([ffmpeg, "-version"], capture_output=True, text=True, timeout=5)
            version_line = result.stdout.split("\n")[0] if result.stdout else "unknown"

            # Check encoders
            enc_result = subprocess.run([ffmpeg, "-encoders"], capture_output=True, text=True, timeout=5)
            encoders = enc_result.stdout if enc_result.stdout else ""

            return {
                "available": True,
                "path": ffmpeg,
                "version": version_line,
                "has_h264": "libx264" in encoders,
                "has_h265": "libx265" in encoders,
                "has_vp9": "libvpx-vp9" in encoders,
                "has_av1": "libaom-av1" in encoders,
                "has_prores": "prores_ks" in encoders,
            }
        except Exception as e:
            return {"available": False, "error": str(e)}

    def __repr__(self) -> str:
        return f"Video({self.width}x{self.height}@{self.fps}fps, {self.scene_count} scenes, {self.total_duration:.1f}s)"

    def __len__(self) -> int:
        return self.total_frames
