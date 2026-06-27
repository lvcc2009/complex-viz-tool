"""
Contour line computation for complex function visualization.

Computes:
  - Phase contours (等幅角线): lines of constant argument arg(f(z)).
  - Modulus contours (等模长线): lines of constant magnitude |f(z)|.

Uses matplotlib's contour algorithm internally.
"""

import numpy as np
from typing import List, Tuple
from dataclasses import dataclass


@dataclass
class ContourSet:
    """Collection of contour lines."""
    levels: np.ndarray           # Contour level values
    paths: List[np.ndarray]      # List of (N, 2) vertex arrays per contour


class ContourCalculator:
    """Compute contour lines from complex function values."""

    @staticmethod
    def phase_contours(values: np.ndarray, X: np.ndarray, Y: np.ndarray,
                       n_lines: int = 12) -> ContourSet:
        """
        Compute phase contour lines (等幅角线).

        These are lines where arg(f(z)) is constant.
        The argument ranges from -π to π.

        Args:
            values: Complex function values.
            X, Y: Coordinate grids.
            n_lines: Number of contour levels.

        Returns:
            ContourSet with phase contour paths.
        """
        phase = np.angle(values)  # [-π, π]

        # Contour levels evenly spaced from -π to π
        levels = np.linspace(-np.pi, np.pi, n_lines + 2)[1:-1]

        return ContourCalculator._extract_contours(phase, X, Y, levels)

    @staticmethod
    def modulus_contours(values: np.ndarray, X: np.ndarray, Y: np.ndarray,
                         n_lines: int = 8) -> ContourSet:
        """
        Compute modulus contour lines (等模长线).

        These are lines where |f(z)| is constant.

        Args:
            values: Complex function values.
            X, Y: Coordinate grids.
            n_lines: Number of contour levels.

        Returns:
            ContourSet with modulus contour paths.
        """
        magnitude = np.abs(values)

        # Handle infinite values for level computation
        valid_mag = magnitude[np.isfinite(magnitude)]
        if len(valid_mag) == 0:
            return ContourSet(levels=np.array([]), paths=[])

        vmin, vmax = np.percentile(valid_mag, [5, 95])

        if vmin <= 0:
            vmin = np.min(valid_mag[valid_mag > 0]) if np.any(valid_mag > 0) else 0.1

        if vmax <= vmin:
            vmax = vmin * 10

        # Logarithmically spaced levels
        levels = np.logspace(np.log10(vmin), np.log10(vmax), n_lines)

        return ContourCalculator._extract_contours(magnitude, X, Y, levels)

    @staticmethod
    def _extract_contours(data: np.ndarray, X: np.ndarray, Y: np.ndarray,
                          levels: np.ndarray) -> ContourSet:
        """
        Extract contour paths from scalar data on a grid.

        Uses matplotlib's contour algorithm to find paths.
        """
        try:
            import matplotlib.pyplot as plt
            fig = plt.figure(figsize=(1, 1), dpi=1)
            ax = fig.add_subplot(111)
            cs = ax.contour(X, Y, data, levels=levels)
            paths = ContourCalculator._paths_to_arrays(cs)
            plt.close(fig)
            return ContourSet(levels=levels, paths=paths)
        except Exception:
            return ContourSet(levels=np.array([]), paths=[])

    @staticmethod
    def _paths_to_arrays(cs) -> List[np.ndarray]:
        """
        Convert matplotlib contour paths to list of (N, 2) numpy arrays.
        """
        paths = []
        for collection in cs.collections:
            for path in collection.get_paths():
                vertices = path.vertices
                if len(vertices) > 1:
                    paths.append(vertices)
        return paths
