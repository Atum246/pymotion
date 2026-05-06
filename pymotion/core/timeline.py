"""Timeline — manages timing, playback, and scene sequencing."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Tuple


@dataclass
class TimelineEvent:
    """An event on the timeline."""
    time: float
    callback: Callable
    name: str = ""
    fired: bool = False


class Timeline:
    """Manages timing and event sequencing for a video.

    Handles global time tracking, scene sequencing, and timed events.
    """

    def __init__(self, fps: float = 30):
        self.fps = fps
        self._events: List[TimelineEvent] = []
        self._markers: Dict[str, float] = {}
        self._current_time: float = 0
        self._total_duration: float = 0

    @property
    def frame_duration(self) -> float:
        """Duration of a single frame in seconds."""
        return 1.0 / self.fps

    @property
    def total_duration(self) -> float:
        return self._total_duration

    def set_duration(self, duration: float) -> Timeline:
        self._total_duration = duration
        return self

    def add_event(self, time: float, callback: Callable, name: str = "") -> Timeline:
        """Add a timed event."""
        self._events.append(TimelineEvent(time=time, callback=callback, name=name))
        self._events.sort(key=lambda e: e.time)
        return self

    def add_marker(self, name: str, time: float) -> Timeline:
        """Add a named time marker."""
        self._markers[name] = time
        return self

    def get_marker(self, name: str) -> Optional[float]:
        """Get time for a named marker."""
        return self._markers.get(name)

    def time_to_frame(self, time: float) -> int:
        """Convert time in seconds to frame number."""
        return int(time * self.fps)

    def frame_to_time(self, frame: int) -> float:
        """Convert frame number to time in seconds."""
        return frame / self.fps

    def get_total_frames(self) -> int:
        """Get total number of frames."""
        return int(self._total_duration * self.fps)

    def get_frame_times(self) -> List[float]:
        """Get list of all frame times."""
        total = self.get_total_frames()
        return [i / self.fps for i in range(total)]

    def fire_events(self, time: float) -> List[Callable]:
        """Fire all events at or before the given time. Returns list of callbacks."""
        fired = []
        for event in self._events:
            if not event.fired and event.time <= time:
                event.fired = True
                fired.append(event.callback)
        return fired

    def reset(self) -> None:
        """Reset all event states."""
        for event in self._events:
            event.fired = False
        self._current_time = 0

    def __repr__(self) -> str:
        return f"Timeline(fps={self.fps}, duration={self._total_duration:.2f}s, frames={self.get_total_frames()})"
