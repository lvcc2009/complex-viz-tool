"""
Cool-tone color theme and global style configuration.

Provides a consistent visual style across all visualization modes.
The domain coloring uses a continuous HSV-based colormap with
cool-toned hues — designed to highlight mathematical structure.
"""

import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
import numpy as np

# --- Core colors ---
BG_COLOR = "#1a1a2e"           # Deep navy background
GRID_COLOR = "#3a3a5e"         # Subtle grid lines
TEXT_COLOR = "#c8c8dc"         # Light lavender text
ACCENT_COLOR = "#5b8cb8"       # Cool blue accent
SURFACE_REAL_COLOR = "#4a90d9" # Blue for real part surface
SURFACE_IMAG_COLOR = "#7eb8c9" # Teal for imaginary part surface
SINGULARITY_COLOR = "#2a2a3a"  # Dark gray for NaN regions

# --- Custom cool-tone colormap for domain coloring ---
# This colormap maps [0, 1] → cool-toned colors cycling through
# blue → teal → violet → indigo → blue
_COOL_COLORS = [
    (0.000, "#2b3a8c"),   # Deep blue
    (0.125, "#3b7db5"),   # Medium blue
    (0.250, "#4ba8a8"),   # Teal
    (0.375, "#5b9a8b"),   # Sage
    (0.500, "#6b6b9b"),   # Lavender
    (0.625, "#7b4b8b"),   # Purple
    (0.750, "#8b3b7b"),   # Violet
    (0.875, "#6b4b9b"),   # Indigo
    (1.000, "#2b3a8c"),   # Deep blue (loop)
]
COOL_COLORMAP = mcolors.LinearSegmentedColormap.from_list("cool_complex", _COOL_COLORS)

# Alternative: HSL-based cyclic colormap for domain coloring
# Phase → hue, Magnitude → lightness
def make_domain_colormap(saturation: float = 0.85) -> mcolors.LinearSegmentedColormap:
    """
    Create a cyclic HSV colormap for domain coloring.

    Hue cycles through cool tones (blue→teal→purple→blue),
    preserving the phase (argument) of the complex function.

    Args:
        saturation: Color saturation level (0.0 – 1.0).

    Returns:
        A matplotlib colormap suitable for imshow.
    """
    N = 256
    hue = np.linspace(0, 1, N)
    # Use cool hue range: 0.5 (cyan) → 0.75 (indigo), skipping warm reds/yellows
    cool_hue = 0.5 + 0.3 * hue  # Maps to [0.5, 0.8] — cyan to violet

    hsv = np.zeros((N, 1, 3))
    hsv[:, 0, 0] = cool_hue
    hsv[:, 0, 1] = saturation
    hsv[:, 0, 2] = 1.0

    rgb = mcolors.hsv_to_rgb(hsv[:, 0, :])
    return mcolors.LinearSegmentedColormap.from_list(
        "domain_cool", rgb, N=N
    )


# Pre-built domain coloring colormap
DOMAIN_COLORMAP = make_domain_colormap()


def apply_theme():
    """Apply global matplotlib style settings."""
    plt.style.use("dark_background")

    # Detect available CJK font on the system
    _cjk_font = _detect_cjk_font()

    plt.rcParams.update({
        "figure.facecolor": BG_COLOR,
        "axes.facecolor": BG_COLOR,
        "axes.edgecolor": GRID_COLOR,
        "axes.labelcolor": TEXT_COLOR,
        "axes.titlecolor": TEXT_COLOR,
        "xtick.color": TEXT_COLOR,
        "ytick.color": TEXT_COLOR,
        "grid.color": GRID_COLOR,
        "grid.alpha": 0.3,
        "text.color": TEXT_COLOR,
        "legend.facecolor": BG_COLOR,
        "legend.edgecolor": GRID_COLOR,
        "figure.dpi": 100,
        "savefig.dpi": 150,
        "savefig.facecolor": BG_COLOR,
        "font.family": "sans-serif",
        "font.sans-serif": [_cjk_font, "DejaVu Sans", "Arial", "Helvetica"],
        "font.size": 10,
        "axes.unicode_minus": False,  # Prevent minus sign from rendering as box
    })


def _detect_cjk_font() -> str:
    """
    Find an available CJK-capable font on the system.

    Priority: Microsoft YaHei > SimHei > SimSun > Noto Sans CJK > fallback.
    """
    from matplotlib.font_manager import findfont, FontProperties

    candidates = [
        "Microsoft YaHei",
        "SimHei",
        "SimSun",
        "KaiTi",
        "FangSong",
        "Noto Sans CJK SC",
        "Noto Sans SC",
        "WenQuanYi Micro Hei",
        "WenQuanYi Zen Hei",
    ]

    for name in candidates:
        try:
            fp = FontProperties(family=name)
            found = findfont(fp, fallback_to_default=False)
            if found and name.lower() in found.lower():
                return name
        except Exception:
            continue

    # Broader fallback: check if any candidate font file exists
    for name in candidates:
        try:
            found = findfont(FontProperties(family=name))
            if found:
                return name
        except Exception:
            continue

    return "sans-serif"
