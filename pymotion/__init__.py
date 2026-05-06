"""
PyMotion — Advanced lightweight video creation framework in Python.

Create videos programmatically with motion graphics, animations,
data visualization, and AI agent support.

Usage:
    from pymotion import Video, Text, Scene, Transition

    v = Video(1920, 1080, fps=30)
    s = v.add_scene(5)
    s.add(Text("Hello World!", size=72))
    v.render("output.mp4")
"""

__version__ = "1.0.0"
__author__ = "PyMotion Contributors"

from pymotion.core.video import Video
from pymotion.core.scene import Scene
from pymotion.core.element import Element
from pymotion.core.timeline import Timeline
from pymotion.core.keyframe import Keyframe, KeyframeTrack
from pymotion.core.property import AnimatedProperty
from pymotion.core.group import Group
from pymotion.core.layer import Layer
from pymotion.core.transition import Transition
from pymotion.core.camera import Camera

from pymotion.components.text import Text
from pymotion.components.shape import Shape, Rect, Circle, Ellipse, Polygon, Star, Arrow, Line
from pymotion.components.image import Image
from pymotion.components.video_clip import VideoClip
from pymotion.components.background import Background, SolidBackground, GradientBackground, ImageBackground
from pymotion.components.svg_element import SVGElement
from pymotion.components.particle_emitter import ParticleEmitter
from pymotion.components.lower_third import LowerThird
from pymotion.components.countdown import Countdown
from pymotion.components.progress_bar import ProgressBar
from pymotion.components.chat_bubble import ChatBubble
from pymotion.components.phone_mockup import PhoneMockup
from pymotion.components.browser_mockup import BrowserMockup
from pymotion.components.ticker import Ticker
from pymotion.components.counter import Counter

from pymotion.audio.track import AudioTrack
from pymotion.audio.visualizer import AudioVisualizer
from pymotion.audio.effects import AudioEffects

from pymotion.charts.bar_chart import BarChart
from pymotion.charts.line_chart import LineChart
from pymotion.charts.pie_chart import PieChart
from pymotion.charts.scatter_chart import ScatterChart
from pymotion.charts.area_chart import AreaChart
from pymotion.charts.radar_chart import RadarChart
from pymotion.charts.candlestick import CandlestickChart
from pymotion.charts.heatmap import HeatmapChart
from pymotion.charts.donut_chart import DonutChart
from pymotion.charts.bubble_chart import BubbleChart

from pymotion.effects.blur import Blur, GaussianBlur, MotionBlur, RadialBlur
from pymotion.effects.color import (
    Brightness, Contrast, Saturation, HueShift, ColorGrade,
    Sepia, Grayscale, Invert, TintColor, LUT
)
from pymotion.effects.glow import Glow, NeonGlow
from pymotion.effects.shadow import DropShadow, InnerShadow
from pymotion.effects.distort import (
    Wave, Twirl, Fisheye, Pixelate, Glitch,
    ChromaticAberration, Noise, Grain
)
from pymotion.effects.particles import (
    ParticleSystem, Fire, Smoke, Rain, Snow,
    Confetti, Sparks, StarField, Bubbles
)
from pymotion.effects.lighting import (
    PointLight, SpotLight, AmbientLight, DirectionalLight,
    LightRays, LensFlare
)
from pymotion.effects.vignette import Vignette
from pymotion.effects.border import Border, RoundedBorder
from pymotion.effects.mask import Mask, ShapeMask, GradientMask, AlphaMask

from pymotion.easing import Easing

from pymotion.themes import Theme, DarkTheme, LightTheme

__all__ = [
    # Core
    "Video", "Scene", "Element", "Timeline", "Keyframe", "KeyframeTrack",
    "AnimatedProperty", "Group", "Layer", "Transition", "Camera",
    # Components
    "Text", "Shape", "Rect", "Circle", "Ellipse", "Polygon", "Star", "Arrow", "Line",
    "Image", "VideoClip", "Background", "SolidBackground", "GradientBackground",
    "ImageBackground", "SVGElement", "ParticleEmitter", "LowerThird", "Countdown",
    "ProgressBar", "ChatBubble", "PhoneMockup", "BrowserMockup", "Ticker", "Counter",
    # Audio
    "AudioTrack", "AudioVisualizer", "AudioEffects",
    # Charts
    "BarChart", "LineChart", "PieChart", "ScatterChart", "AreaChart",
    "RadarChart", "CandlestickChart", "HeatmapChart", "DonutChart", "BubbleChart",
    # Effects
    "Blur", "GaussianBlur", "MotionBlur", "RadialBlur",
    "Brightness", "Contrast", "Saturation", "HueShift", "ColorGrade",
    "Sepia", "Grayscale", "Invert", "TintColor", "LUT",
    "Glow", "NeonGlow", "DropShadow", "InnerShadow",
    "Wave", "Twirl", "Fisheye", "Pixelate", "Glitch",
    "ChromaticAberration", "Noise", "Grain",
    "ParticleSystem", "Fire", "Smoke", "Rain", "Snow",
    "Confetti", "Sparks", "StarField", "Bubbles",
    "PointLight", "SpotLight", "AmbientLight", "DirectionalLight",
    "LightRays", "LensFlare",
    "Vignette", "Border", "RoundedBorder",
    "Mask", "ShapeMask", "GradientMask", "AlphaMask",
    # Utilities
    "Easing", "Theme", "DarkTheme", "LightTheme",
]
