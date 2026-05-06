"""AI agent integration — skills, tools, and API for AI coding agents."""

from __future__ import annotations

import json
import os
from typing import Any, Dict, List, Optional


class PyMotionAITool:
    """AI tool interface for PyMotion — enables AI agents to create videos programmatically.

    Compatible with: OpenClaw, Claude Code, Codex, Cursor, LangChain, AutoGen
    """

    TOOL_SCHEMA = {
        "name": "pymotion",
        "description": "Create videos programmatically with Python. Supports text, shapes, images, charts, animations, transitions, audio, and effects.",
        "parameters": {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["create_video", "add_scene", "add_element", "render", "list_templates", "get_info"],
                    "description": "Action to perform"
                },
                "config": {
                    "type": "object",
                    "description": "Video/scene/element configuration"
                }
            },
            "required": ["action"]
        }
    }

    @staticmethod
    def get_skill_md() -> str:
        """Get the SKILL.md content for AI agent integration."""
        return '''# PyMotion — Video Creation Skill

## Overview
Create videos programmatically using PyMotion, a lightweight Python video framework.

## Quick Start
```python
from pymotion import Video, Text, Scene, Transition

v = Video(1920, 1080, fps=30)
s = v.add_scene(5)
s.add(Text("Hello World!", size=72, color="white"))
v.render("output.mp4")
```

## Key Components

### Video
- `Video(width, height, fps)` — Create a video
- `Video.from_preset("1080p")` — Use resolution preset
- `.add_scene(duration)` — Add a scene
- `.render("output.mp4")` — Render to file

### Text
- `Text("text", size=48, color="white")` — Text element
- `.set_animate("typewriter")` — Animate text
- `.set_shadow()`, `.set_glow()`, `.set_outline()` — Text effects

### Shapes
- `Rect(width, height, fill="blue")` — Rectangle
- `Circle(width, height, fill="red")` — Circle
- `Star(points=5)` — Star shape
- `Arrow(direction="right")` — Arrow

### Images
- `Image("path.png", fit="cover")` — Display image
- `.set_ken_burns()` — Pan & zoom effect

### Charts
- `BarChart(labels, values)` — Bar chart
- `LineChart(labels, values)` — Line chart
- `PieChart(labels, values)` — Pie chart
- `ScatterChart(points)` — Scatter plot
- `RadarChart(labels, values)` — Radar chart
- `CandlestickChart(ohlc)` — Financial chart
- `HeatmapChart(matrix)` — Heatmap

### Transitions
- `Transition.FADE(duration=1)` — Fade through black
- `Transition.DISSOLVE()` — Cross dissolve
- `Transition.WIPE_LEFT()` — Wipe left
- `Transition.SLIDE_LEFT()` — Slide left
- `Transition.ZOOM_IN()` — Zoom in
- `Transition.BLUR()` — Blur transition
- `Transition.GLITCH()` — Glitch effect
- `Transition.IRIS()` — Circle iris
- `Transition.CLOCK()` — Clock wipe

### Effects
- `GaussianBlur(radius=5)` — Blur
- `Glow(color, radius)` — Glow effect
- `DropShadow()` — Drop shadow
- `Noise(amount=0.1)` — Noise overlay
- `Vignette()` — Vignette
- `ChromaticAberration()` — RGB split
- `Glitch()` — Glitch effect

### Particles
- `ParticleEmitter(preset="fire")` — Fire
- `ParticleEmitter(preset="confetti")` — Confetti
- `ParticleEmitter(preset="snow")` — Snow
- `ParticleEmitter(preset="rain")` — Rain
- `ParticleEmitter(preset="sparks")` — Sparks

### Audio
- `AudioTrack("music.mp3", volume=0.5)` — Audio track
- `AudioVisualizer(style="bars")` — Audio visualization
- `AudioTrack.from_tts("Hello!")` — Text-to-speech

### Components
- `LowerThird(name, title)` — Name tag
- `Countdown(from_time=10)` — Countdown timer
- `ProgressBar(value=0.5)` — Progress bar
- `ChatBubble(text, sender="me")` — Chat message
- `PhoneMockup(content)` — Phone frame
- `BrowserMockup(content, url)` — Browser frame
- `Ticker(items)` — News ticker
- `Counter(from_value=0, to_value=100)` — Animated counter

### Camera
- `Camera(x, y, zoom)` — Virtual camera
- `.set_shake(intensity=5)` — Camera shake
- `.follow("element_name")` — Follow element
- `.set_preset("handheld")` — Camera preset

### Easing
- Available: linear, ease_in/out_quad, ease_in/out_cubic, ease_in/out_elastic, ease_in/out_bounce, spring, and 30+ more

### Themes
- `DarkTheme()`, `LightTheme()`, `NeonTheme()`, `CorporateTheme()`, `SunsetTheme()`

## CLI
```bash
pymotion render script.py -o output.mp4
pymotion preview script.py -t 2.5
pymotion check
pymotion template list
```

## Tips
- Use `Video.from_preset("tiktok")` for platform-specific sizes
- Chain methods: `s.add(Text("Hi").set_animate("typewriter"))`
- Use `v.render_variants(data_list)` for batch rendering
- Export templates with `v.save_template("template.json")`
'''

    @staticmethod
    def get_openclaw_skill() -> Dict[str, Any]:
        """Get OpenClaw skill configuration."""
        return {
            "name": "pymotion",
            "description": "Create videos programmatically with PyMotion",
            "version": "1.0.0",
            "skill_md": PyMotionAITool.get_skill_md(),
            "tools": [
                {
                    "name": "pymotion_create_video",
                    "description": "Create a new video with specified dimensions and FPS",
                    "parameters": {
                        "width": {"type": "integer", "default": 1920},
                        "height": {"type": "integer", "default": 1080},
                        "fps": {"type": "number", "default": 30},
                    }
                },
                {
                    "name": "pymotion_render",
                    "description": "Render the video to a file",
                    "parameters": {
                        "output_path": {"type": "string", "required": True},
                        "codec": {"type": "string", "default": "h264"},
                        "quality": {"type": "string", "default": "high"},
                    }
                }
            ]
        }

    @staticmethod
    def get_langchain_tool():
        """Get LangChain tool definition."""
        try:
            from langchain.tools import StructuredTool
            from pydantic import BaseModel, Field

            class CreateVideoInput(BaseModel):
                width: int = Field(default=1920, description="Video width")
                height: int = Field(default=1080, description="Video height")
                fps: float = Field(default=30, description="Frames per second")

            def create_video(width=1920, height=1080, fps=30):
                from pymotion import Video
                return Video(width=width, height=height, fps=fps)

            return StructuredTool.from_function(
                func=create_video,
                name="pymotion_create_video",
                description="Create a video with PyMotion",
                args_schema=CreateVideoInput,
            )
        except ImportError:
            return None

    @staticmethod
    def generate_code(description: str) -> str:
        """Generate PyMotion code from a text description.

        This provides a template that AI agents can use as a starting point.
        """
        return f'''"""
{description}
Generated by PyMotion AI Tool
"""
from pymotion import Video, Text, Scene, Transition, Easing
from pymotion.components.background import GradientBackground

# Create video
video = Video(1920, 1080, fps=30)

# Add background
bg = GradientBackground(
    colors=[(20, 20, 40, 255), (40, 40, 80, 255)],
    direction="vertical"
)

# Scene 1
scene1 = video.add_scene(5, name="intro")
scene1.set_background((20, 20, 40, 255))
scene1.add(Text("Hello World!", size=96, color="white", anchor="center")
           .set_position(960, 540)
           .set_animate("typewriter", duration=1.5))

# Scene 2
scene2 = video.add_scene(5, name="content")
scene2.set_background((30, 30, 50, 255))
scene2.add(Text("Welcome to PyMotion", size=64, color="white", anchor="center")
           .set_position(960, 540)
           .set_animate("fade_word", duration=1))

# Render
video.render("output.mp4", quality="high")
print("Video rendered successfully!")
'''
