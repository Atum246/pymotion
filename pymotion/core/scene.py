"""Scene — a single scene in a video, containing elements and layers."""

from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional, Tuple

from PIL import Image as PILImage

from pymotion.core.element import Element
from pymotion.core.group import Group
from pymotion.core.layer import Layer
from pymotion.core.camera import Camera
from pymotion.core.transition import Transition
from pymotion.audio.track import AudioTrack


class Scene:
    """A scene in a video — holds elements, layers, camera, and audio.

    Scenes are the primary organizational unit. Each scene has a duration
    and can contain multiple elements organized in layers.
    """

    def __init__(
        self,
        duration: float = 5.0,
        width: int = 1920,
        height: int = 1080,
        name: str = "",
        background: Optional[Tuple[int, int, int, int]] = None,
    ):
        self.name = name
        self.duration = duration
        self.width = width
        self.height = height

        # Elements & layers
        self._elements: List[Element] = []
        self._layers: List[Layer] = []
        self._default_layer: Optional[Layer] = None

        # Camera
        self.camera: Optional[Camera] = None

        # Audio
        self._audio_tracks: List[AudioTrack] = []

        # Background
        self._background = background or (0, 0, 0, 255)
        self._background_element: Optional[Any] = None

        # Transitions
        self._transition_in: Optional[Transition] = None
        self._transition_out: Optional[Transition] = None

        # Callbacks
        self._on_enter: Optional[Callable] = None
        self._on_exit: Optional[Callable] = None

        # Markers
        self._markers: Dict[str, float] = {}

        # Timing offset (set by Video when sequencing)
        self._time_offset: float = 0

    # ── Element Management ──────────────────────────────────

    def add(self, element: Element) -> Scene:
        """Add an element to this scene (on the default layer)."""
        if self._default_layer is None:
            self._default_layer = Layer(name="default", width=self.width, height=self.height)
            self._layers.insert(0, self._default_layer)
        self._default_layer.add(element)
        self._elements.append(element)
        return self

    def add_layer(self, layer: Layer) -> Layer:
        """Add a named compositing layer."""
        layer.width.set(self.width)
        layer.height.set(self.height)
        self._layers.append(layer)
        self._layers.sort(key=lambda l: l.z_index)
        return layer

    def get_layer(self, name: str) -> Optional[Layer]:
        """Get a layer by name."""
        for layer in self._layers:
            if layer.name == name:
                return layer
        return None

    def remove(self, element: Element) -> Scene:
        """Remove an element from this scene."""
        if element in self._elements:
            self._elements.remove(element)
        for layer in self._layers:
            layer.remove(element)
        return self

    # ── Camera ──────────────────────────────────────────────

    def set_camera(self, camera: Camera) -> Scene:
        """Set the camera for this scene."""
        self.camera = camera
        return self

    # ── Background ──────────────────────────────────────────

    def set_background(self, background: Any) -> Scene:
        """Set scene background — can be color tuple, gradient, or element."""
        if isinstance(background, (tuple, list)):
            self._background = tuple(background)
        else:
            self._background_element = background
        return self

    # ── Audio ───────────────────────────────────────────────

    def add_audio(self, audio: AudioTrack) -> Scene:
        """Add an audio track to this scene."""
        self._audio_tracks.append(audio)
        return self

    # ── Transitions ─────────────────────────────────────────

    def set_transition_in(self, transition: Transition) -> Scene:
        self._transition_in = transition
        return self

    def set_transition_out(self, transition: Transition) -> Scene:
        self._transition_out = transition
        return self

    # ── Markers ─────────────────────────────────────────────

    def add_marker(self, name: str, time: float) -> Scene:
        self._markers[name] = time
        return self

    def get_marker(self, name: str) -> Optional[float]:
        return self._markers.get(name)

    # ── Callbacks ───────────────────────────────────────────

    def on_enter(self, callback: Callable) -> Scene:
        self._on_enter = callback
        return self

    def on_exit(self, callback: Callable) -> Scene:
        self._on_exit = callback
        return self

    # ── Rendering ───────────────────────────────────────────

    def render_frame(self, time: float) -> PILImage.Image:
        """Render a single frame at the given local time.

        Args:
            time: Time in seconds relative to this scene's start

        Returns:
            RGBA PIL Image
        """
        if time < 0 or time > self.duration:
            return PILImage.new("RGBA", (self.width, self.height), (0, 0, 0, 0))

        # Start with background
        frame = self._render_background()

        # Render each layer
        for layer in self._layers:
            if layer.is_visible_at(time):
                layer_frame = layer.render(time)
                if layer_frame.mode == "RGBA":
                    frame.alpha_composite(layer_frame)
                else:
                    frame.paste(layer_frame)

        # Apply camera
        if self.camera is not None:
            frame = self.camera.apply_to_frame(frame, time)

        return frame

    def _render_background(self) -> PILImage.Image:
        """Render the scene background."""
        if self._background_element is not None:
            return self._background_element.render(0)

        bg = self._background
        if len(bg) == 3:
            bg = (*bg, 255)
        return PILImage.new("RGBA", (self.width, self.height), bg)

    def get_audio_tracks(self) -> List[AudioTrack]:
        """Get all audio tracks in this scene."""
        return list(self._audio_tracks)

    @property
    def element_count(self) -> int:
        return len(self._elements)

    def __repr__(self) -> str:
        return f"Scene(name={self.name!r}, duration={self.duration}s, elements={self.element_count})"
