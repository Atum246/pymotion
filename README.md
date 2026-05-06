# 🐍 PyMotion

**Advanced lightweight video creation framework in Python.**

Create videos programmatically with motion graphics, animations, data visualization, and AI agent support.

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![FFmpeg](https://img.shields.io/badge/FFmpeg-required-orange.svg)](https://ffmpeg.org)

---

## ✨ Features

- 🎬 **Full video engine** — scenes, layers, timeline, transitions
- ✍️ **Rich text** — fonts, shadows, outlines, glow, gradients, animations
- 🔷 **Shapes** — rect, circle, polygon, star, arrow with fills & strokes
- 🖼️ **Images** — crop, resize, filters, Ken Burns effect
- 📊 **Charts** — bar, line, pie, scatter, radar, candlestick, heatmap
- 🎭 **Animations** — 30+ easing functions, keyframe system
- ✨ **Effects** — blur, glow, shadow, glitch, particles, lighting, vignette
- 🎵 **Audio** — multi-track, TTS, visualizer, effects
- 🎥 **Transitions** — fade, dissolve, wipe, slide, zoom, glitch, iris, clock
- 📱 **Components** — lower thirds, countdowns, chat bubbles, phone/browser mockups
- 🎨 **Themes** — dark, light, neon, corporate, sunset
- 🤖 **AI agents** — OpenClaw, Claude Code, Codex, LangChain compatible
- 📦 **Lightweight** — minimal RAM, frame-by-frame streaming to FFmpeg
- 🚀 **Fast** — no browser, no Node.js, pure Python + FFmpeg

## 🚀 Quick Start

```bash
pip install pymotion
```

```python
from pymotion import Video, Text, Transition

v = Video(1920, 1080, fps=30)

s1 = v.add_scene(5)
s1.add(Text("Hello World!", size=96, color="white", anchor="center")
       .set_position(960, 540)
       .set_animate("typewriter", duration=1.5))

s2 = v.add_scene(5, transition=Transition.DISSOLVE())
s2.add(Text("Welcome to PyMotion", size=64, color="white", anchor="center")
       .set_position(960, 540))

v.render("output.mp4")
```

## 📊 Charts

```python
from pymotion import Video, BarChart, PieChart, LineChart

v = Video(1920, 1080)
s = v.add_scene(5)

chart = BarChart(
    labels=["Jan", "Feb", "Mar", "Apr", "May"],
    values=[100, 150, 120, 200, 180],
    title="Monthly Sales",
    animate=True,
)
s.add(chart)
v.render("chart.mp4")
```

## 🎭 Animations & Effects

```python
from pymotion import Video, Text, ParticleEmitter, GaussianBlur, Glow

v = Video(1920, 1080)
s = v.add_scene(5)

# Text with glow
text = Text("Glowing!", size=96, color="cyan")
text.set_glow(color=(0, 255, 255, 128), radius=15)
s.add(text)

# Particles
s.add(ParticleEmitter(preset="confetti"))
v.render("effects.mp4")
```

## 🎵 Audio

```python
from pymotion import Video, AudioTrack, AudioVisualizer

v = Video(1920, 1080)
s = v.add_scene(10)

# Add music
s.add_audio(AudioTrack("music.mp3", volume=0.5))

# Audio visualizer
s.add(AudioVisualizer(style="bars", num_bars=32))
v.render("music_video.mp4")
```

## 📱 Components

```python
from pymotion import *

v = Video(1920, 1080)
s = v.add_scene(5)

# Lower third
s.add(LowerThird(name="John Doe", title="CEO", style="modern"))

# Chat bubbles
s.add(ChatBubble("Hey!", sender="them", style="imessage"))
s.add(ChatBubble("Hello!", sender="me", style="imessage"))

# Countdown
s.add(Countdown(from_time=10, style="circular"))

v.render("components.mp4")
```

## 🎬 Transitions

```python
from pymotion import Video, Text, Transition

v = Video(1920, 1080)

s1 = v.add_scene(3)
s1.add(Text("Scene 1", size=72, color="white", anchor="center").set_position(960, 540))

s2 = v.add_scene(3, transition=Transition.GLITCH(duration=1))
s2.add(Text("Scene 2", size=72, color="white", anchor="center").set_position(960, 540))

s3 = v.add_scene(3, transition=Transition.IRIS(duration=0.8))
s3.add(Text("Scene 3", size=72, color="white", anchor="center").set_position(960, 540))

v.render("transitions.mp4")
```

## 🖥️ CLI

```bash
# Render
pymotion render my_video.py -o output.mp4 --codec h265 --quality ultra

# Preview
pymotion preview my_video.py -t 2.5 -o preview.png

# System check
pymotion check

# Templates
pymotion template list
```

## 🤖 AI Agent Integration

### OpenClaw
```bash
# Install the skill
pymotion check
```

### Claude Code / Codex
```python
# PyMotion works as a standard Python library
# AI agents can import and use it directly
from pymotion import Video, Text, BarChart
```

### LangChain
```python
from pymotion.ai import PyMotionAITool
tool = PyMotionAITool.get_langchain_tool()
```

## 📐 Resolution Presets

```python
Video.from_preset("1080p")       # 1920x1080
Video.from_preset("4k")          # 3840x2160
Video.from_preset("tiktok")      # 1080x1920
Video.from_preset("instagram")   # 1080x1080
Video.from_preset("youtube")     # 1920x1080
Video.from_preset("twitter")     # 1280x720
Video.from_preset("story")       # 1080x1920
```

## ⚡ Performance

| Metric | Remotion | PyMotion |
|--------|----------|----------|
| RAM (1080p) | ~2-4 GB | ~100-300 MB |
| Startup | ~10-30s | ~1-3s |
| Install size | ~500MB+ | ~20-50MB |
| Needs display | Yes | No |

## 📦 Installation

```bash
# Basic
pip install pymotion

# With all features
pip install pymotion[full]

# With Cairo (better vector graphics)
pip install pymotion[cairo]

# With TTS
pip install pymotion[tts]
```

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

**Built with ❤️ by the PyMotion community**
