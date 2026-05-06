# PyMotion — OpenClaw Skill

## Description
Create videos programmatically with PyMotion — a lightweight Python video framework.

## Usage
Import PyMotion and create videos using Python code:

```python
from pymotion import Video, Text, Transition, BarChart
```

## Quick Reference

### Create a video
```python
v = Video(1920, 1080, fps=30)
s = v.add_scene(5)
s.add(Text("Hello!", size=72, color="white"))
v.render("output.mp4")
```

### Resolution presets
`1080p`, `4k`, `tiktok`, `instagram`, `youtube`, `twitter`, `story`, `square`

### Elements
- `Text(text, size, color)` — Rich text with animations
- `Rect/Circle/Star/Polygon` — Shapes
- `Image(path)` — Images with filters
- `BarChart/LineChart/PieChart` — Data visualization
- `ParticleEmitter(preset)` — Particles (fire, snow, confetti, etc.)
- `LowerThird/Countdown/ProgressBar/ChatBubble` — UI components
- `AudioTrack/Visualizer` — Audio

### Transitions
`FADE`, `DISSOLVE`, `WIPE_*`, `SLIDE_*`, `ZOOM_*`, `BLUR`, `GLITCH`, `IRIS`, `CLOCK`

### Effects
`GaussianBlur`, `Glow`, `DropShadow`, `Noise`, `Vignette`, `Glitch`, `ChromaticAberration`

### CLI
```bash
pymotion render script.py -o output.mp4
pymotion check
```

## Tips
- Use `Video.from_preset("tiktok")` for platform sizes
- Chain methods for clean code
- Use `v.render_variants(data)` for batch rendering
- All effects are lightweight — no GPU required
