"""Themes — color presets and design tokens for consistent styling."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Tuple


@dataclass
class Theme:
    """Design theme with color tokens."""
    name: str = "custom"

    # Backgrounds
    bg_primary: Tuple = (0, 0, 0, 255)
    bg_secondary: Tuple = (30, 30, 30, 255)
    bg_tertiary: Tuple = (50, 50, 50, 255)

    # Text
    text_primary: Tuple = (255, 255, 255, 255)
    text_secondary: Tuple = (200, 200, 200, 255)
    text_muted: Tuple = (150, 150, 150, 255)

    # Accent
    accent_primary: Tuple = (66, 133, 244, 255)
    accent_secondary: Tuple = (234, 67, 53, 255)
    accent_success: Tuple = (52, 168, 83, 255)
    accent_warning: Tuple = (251, 188, 4, 255)
    accent_danger: Tuple = (234, 67, 53, 255)
    accent_info: Tuple = (38, 198, 218, 255)

    # Chart colors
    chart_colors: List[Tuple] = field(default_factory=lambda: [
        (66, 133, 244, 255), (234, 67, 53, 255), (251, 188, 4, 255),
        (52, 168, 83, 255), (171, 71, 188, 255), (255, 112, 67, 255),
        (38, 198, 218, 255), (255, 167, 38, 255),
    ])

    # Effects
    shadow_color: Tuple = (0, 0, 0, 100)
    glow_color: Tuple = (255, 255, 255, 50)
    border_color: Tuple = (255, 255, 255, 30)

    # Gradients
    gradient_primary: List[Tuple] = field(default_factory=lambda: [(66, 133, 244, 255), (171, 71, 188, 255)])
    gradient_secondary: List[Tuple] = field(default_factory=lambda: [(234, 67, 53, 255), (251, 188, 4, 255)])
    gradient_bg: List[Tuple] = field(default_factory=lambda: [(0, 0, 0, 255), (30, 30, 30, 255)])

    # Typography
    font_primary: str = ""
    font_size_title: int = 48
    font_size_heading: int = 36
    font_size_body: int = 24
    font_size_caption: int = 18

    # Spacing
    spacing_xs: int = 4
    spacing_sm: int = 8
    spacing_md: int = 16
    spacing_lg: int = 24
    spacing_xl: int = 32

    # Border radius
    radius_sm: int = 4
    radius_md: int = 8
    radius_lg: int = 16
    radius_xl: int = 24
    radius_full: int = 9999


class DarkTheme(Theme):
    """Dark theme — default for most videos."""
    name = "dark"


class LightTheme(Theme):
    """Light theme."""
    name = "light"
    bg_primary = (255, 255, 255, 255)
    bg_secondary = (245, 245, 245, 255)
    bg_tertiary = (230, 230, 230, 255)
    text_primary = (20, 20, 20, 255)
    text_secondary = (60, 60, 60, 255)
    text_muted = (120, 120, 120, 255)
    border_color = (0, 0, 0, 20)
    shadow_color = (0, 0, 0, 30)
    gradient_bg = [(255, 255, 255, 255), (240, 240, 240, 255)]


class NeonTheme(Theme):
    """Neon theme — vibrant, glowing colors."""
    name = "neon"
    bg_primary = (10, 10, 30, 255)
    bg_secondary = (20, 20, 50, 255)
    accent_primary = (0, 255, 255, 255)
    accent_secondary = (255, 0, 255, 255)
    accent_success = (0, 255, 128, 255)
    accent_warning = (255, 255, 0, 255)
    glow_color = (0, 255, 255, 100)
    gradient_primary = [(0, 255, 255, 255), (255, 0, 255, 255)]
    gradient_secondary = [(255, 0, 128, 255), (255, 255, 0, 255)]


class CorporateTheme(Theme):
    """Corporate/professional theme."""
    name = "corporate"
    bg_primary = (255, 255, 255, 255)
    bg_secondary = (240, 244, 248, 255)
    text_primary = (30, 41, 59, 255)
    text_secondary = (100, 116, 139, 255)
    accent_primary = (30, 64, 175, 255)
    accent_secondary = (5, 150, 105, 255)
    gradient_primary = [(30, 64, 175, 255), (5, 150, 105, 255)]


class SunsetTheme(Theme):
    """Warm sunset theme."""
    name = "sunset"
    bg_primary = (20, 10, 30, 255)
    gradient_primary = [(255, 100, 50, 255), (255, 0, 128, 255)]
    gradient_secondary = [(255, 200, 50, 255), (255, 50, 100, 255)]
    gradient_bg = [(20, 10, 30, 255), (40, 20, 60, 255)]
    accent_primary = (255, 100, 50, 255)
    accent_secondary = (255, 0, 128, 255)


# Theme registry
THEMES: Dict[str, type] = {
    "dark": DarkTheme,
    "light": LightTheme,
    "neon": NeonTheme,
    "corporate": CorporateTheme,
    "sunset": SunsetTheme,
}


def get_theme(name: str) -> Theme:
    """Get a theme by name."""
    if name in THEMES:
        return THEMES[name]()
    return DarkTheme()
