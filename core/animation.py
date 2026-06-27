"""
Parameter animation engine for complex functions.

Generates a sequence of domain-colored frames as a parameter varies,
enabling real-time exploration of branch cut dynamics and parameter
dependence (e.g., f(z) = z^c as c changes).
"""

import numpy as np
from typing import Callable, List, Dict, Any
from core.evaluator import ComplexEvaluator
from core.domain_coloring import DomainColoringEngine


class AnimationEngine:
    """Generate frame sequences for parameterized complex functions."""

    @staticmethod
    def generate_frames(func: Callable,
                        X: np.ndarray,
                        Y: np.ndarray,
                        c_values: np.ndarray,
                        saturation: float = 0.85,
                        grid_spacing: int = 10) -> List[Dict[str, Any]]:
        """
        Generate domain-colored frames for each parameter value.

        Args:
            func: Parametric function f(z, c) → complex.
            X, Y: Coordinate grids (constant across frames).
            c_values: Array of parameter values to sample.
            saturation: HSV saturation for domain coloring.
            grid_spacing: Pixel spacing for grid overlay.

        Returns:
            List of dicts, each with keys:
                'c_value': float — parameter value
                'image': np.ndarray — (H, W, 3) uint8 RGB
                'extent': tuple — [x_min, x_max, y_min, y_max]
        """
        frames = []

        for c in c_values:
            # Evaluate f(z, c) on the grid
            result = ComplexEvaluator.evaluate(func, X, Y, c=c)

            # Domain coloring
            coloring = DomainColoringEngine.compute_with_grid(
                result.values, X, Y,
                grid_spacing=grid_spacing,
                saturation=saturation
            )

            frames.append({
                'c_value': float(c),
                'image': coloring.rgb_image,
                'extent': coloring.extent,
            })

        return frames

    @staticmethod
    def generate_frames_fast(func: Callable,
                             X: np.ndarray,
                             Y: np.ndarray,
                             c_values: np.ndarray,
                             saturation: float = 0.85) -> List[Dict[str, Any]]:
        """
        Generate frames WITHOUT grid overlay (faster, for high frame counts).

        Args:
            func: Parametric function f(z, c) → complex.
            X, Y: Coordinate grids.
            c_values: Array of parameter values.
            saturation: HSV saturation.

        Returns:
            List of frame dicts (same structure as generate_frames).
        """
        frames = []

        for c in c_values:
            result = ComplexEvaluator.evaluate(func, X, Y, c=c)
            coloring = DomainColoringEngine.compute(
                result.values, X, Y,
                saturation=saturation
            )

            frames.append({
                'c_value': float(c),
                'image': coloring.rgb_image,
                'extent': coloring.extent,
            })

        return frames
