"""
Domain coloring engine for complex functions.

Maps complex function values to colors:
  - Hue (色相)   ← argument / phase: arg(f(z))
  - Brightness (亮度) ← magnitude: |f(z)|

Uses cool-tone HSV colormap for visual appeal.
Supports optional contour line overlay and coordinate grid overlay.
"""

import numpy as np
from typing import Optional, Tuple
from dataclasses import dataclass


@dataclass
class DomainColoringResult:
    """Output of domain coloring computation."""
    rgb_image: np.ndarray       # (H, W, 3) uint8 RGB image
    extent: Tuple[float, float, float, float]  # [x_min, x_max, y_min, y_max]


class DomainColoringEngine:
    """Compute domain-colored representations of complex functions."""

    @staticmethod
    def compute(values: np.ndarray,
                X: np.ndarray,
                Y: np.ndarray,
                saturation: float = 0.85) -> DomainColoringResult:
        """
        Convert complex values to a domain-colored RGB image.

        Algorithm:
          H = arg(f(z)) / (2*pi)  mapped to [0, 1] (cool-tone hue range)
          S = saturation (constant, for visual consistency)
          V = f(|f(z)|) where f is a brightness mapping function

        NaN/Inf values are rendered in a dark neutral color.

        Args:
            values: Complex array from evaluator.
            X: Real-part coordinate grid.
            Y: Imaginary-part coordinate grid.
            saturation: HSV saturation level.

        Returns:
            DomainColoringResult with RGB image and extent for imshow.
        """
        rows, cols = values.shape

        # --- Phase (hue): arg(f(z)) ---
        phase = np.angle(values)  # range [-pi, pi]
        hue = (phase + np.pi) / (2 * np.pi)  # normalize to [0, 1]

        # --- Magnitude (brightness): |f(z)| ---
        magnitude = np.abs(values)

        # Brightness mapping: logarithmic compression
        # log(1 + r) maps [0, ∞) → [0, ∞) smoothly
        brightness = np.log1p(magnitude)

        # Normalize brightness to [0.1, 1.0] (avoid pure black for visibility)
        b_min = np.min(brightness[np.isfinite(brightness)]) if np.any(np.isfinite(brightness)) else 0
        b_max = np.max(brightness[np.isfinite(brightness)]) if np.any(np.isfinite(brightness)) else 1
        if b_max > b_min:
            brightness = 0.1 + 0.9 * (brightness - b_min) / (b_max - b_min)
        else:
            brightness = np.full_like(brightness, 0.5)

        # --- Build HSV image ---
        hsv = np.zeros((rows, cols, 3))
        # Map hue to cool-tone range: 0.5 (cyan) → 0.8 (violet)
        hsv[:, :, 0] = 0.5 + 0.3 * hue
        hsv[:, :, 1] = saturation
        hsv[:, :, 2] = np.clip(brightness, 0.0, 1.0)

        # Handle singularities (NaN/Inf) — render as dark neutral
        invalid = ~np.isfinite(values.real) | ~np.isfinite(values.imag)
        invalid |= ~np.isfinite(magnitude)
        hsv[invalid, :] = [0.65, 0.1, 0.15]  # Dark blue-gray

        # --- Convert HSV to RGB ---
        from matplotlib.colors import hsv_to_rgb
        rgb = hsv_to_rgb(hsv)
        rgb_image = (rgb * 255).astype(np.uint8)

        # Extent for imshow: [x_min, x_max, y_min, y_max]
        extent = [X.min(), X.max(), Y.min(), Y.max()]

        return DomainColoringResult(rgb_image=rgb_image, extent=extent)

    @staticmethod
    def compute_with_grid(values: np.ndarray, X: np.ndarray, Y: np.ndarray,
                          grid_spacing: int = 10,
                          saturation: float = 0.85) -> DomainColoringResult:
        """
        Compute domain coloring with coordinate grid overlay.

        Draws a rectangular grid on top of the colored image showing
        how the original complex-plane grid maps into the visualization.

        Args:
            grid_spacing: Pixel spacing between grid lines.
            saturation: HSV saturation level.

        Returns:
            DomainColoringResult with grid lines drawn on the RGB image.
        """
        result = DomainColoringEngine.compute(values, X, Y, saturation)

        # Overlay grid lines
        rows, cols = values.shape
        rgb = result.rgb_image.astype(np.float64)

        # Horizontal grid lines
        for i in range(0, rows, grid_spacing):
            rgb[i, :, :] = 0.3 * rgb[i, :, :] + 0.7 * 255  # Lighten

        # Vertical grid lines
        for j in range(0, cols, grid_spacing):
            rgb[:, j, :] = 0.3 * rgb[:, j, :] + 0.7 * 255

        result.rgb_image = np.clip(rgb, 0, 255).astype(np.uint8)
        return result
