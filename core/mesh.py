"""
Mesh grid and parametric path generator for complex function visualization.

Generates 2D grids (for domain coloring, decomposition) and 1D paths
(for 3D surface trajectories).
"""

import numpy as np
from typing import Tuple, Callable, Optional


class MeshGenerator:
    """Generate grids and paths in the complex plane."""

    @staticmethod
    def rectangular_grid(x_range: Tuple[float, float],
                         y_range: Tuple[float, float],
                         resolution: int = 500) -> Tuple[np.ndarray, np.ndarray]:
        """
        Generate a rectangular grid for domain coloring or surface plotting.

        Args:
            x_range: (x_min, x_max) for the real axis.
            y_range: (y_min, y_max) for the imaginary axis.
            resolution: Number of sample points per axis.

        Returns:
            (X, Y) 2D coordinate arrays where Z = X + iY.
        """
        x = np.linspace(x_range[0], x_range[1], resolution)
        y = np.linspace(y_range[0], y_range[1], resolution)
        X, Y = np.meshgrid(x, y)
        return X, Y

    @staticmethod
    def linear_path(z_start: complex, z_end: complex,
                    n_points: int = 500) -> Tuple[np.ndarray, np.ndarray]:
        """
        Generate a straight-line path between two complex points.

        Args:
            z_start: Starting point in the complex plane.
            z_end: Ending point in the complex plane.
            n_points: Number of sample points.

        Returns:
            (X, Y) 1D coordinate arrays along the path.
        """
        t = np.linspace(0, 1, n_points)
        z_path = z_start + t * (z_end - z_start)
        return z_path.real, z_path.imag

    @staticmethod
    def circular_path(center: complex, radius: float,
                      n_points: int = 500) -> Tuple[np.ndarray, np.ndarray]:
        """
        Generate a circular path around a center point.

        Args:
            center: Center of the circle.
            radius: Radius of the circle.
            n_points: Number of sample points.

        Returns:
            (X, Y) 1D coordinate arrays along the circle.
        """
        theta = np.linspace(0, 2 * np.pi, n_points)
        z_path = center + radius * np.exp(1j * theta)
        return z_path.real, z_path.imag

    @staticmethod
    def parametric_path(t_range: Tuple[float, float],
                        x_func: Callable[[np.ndarray], np.ndarray],
                        y_func: Callable[[np.ndarray], np.ndarray],
                        n_points: int = 500) -> Tuple[np.ndarray, np.ndarray]:
        """
        Generate a custom parametric path.

        Args:
            t_range: (t_min, t_max) parameter range.
            x_func: Function mapping t → x (real part).
            y_func: Function mapping t → y (imaginary part).
            n_points: Number of sample points.

        Returns:
            (X, Y) 1D coordinate arrays along the path.
        """
        t = np.linspace(t_range[0], t_range[1], n_points)
        return x_func(t), y_func(t)
