"""
3D surface engine for complex function visualization.

Computes function value trajectories in 3D space along
user-specified parametric paths (lines, circles, custom curves).
"""

import numpy as np
from typing import Tuple, Callable


class Surface3DEngine:
    """Compute 3D surface / trajectory data from complex functions."""

    @staticmethod
    def compute_trajectory(func: Callable,
                           path_X: np.ndarray,
                           path_Y: np.ndarray,
                           component: str = "modulus") -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Compute a 3D trajectory of function values along a path.

        Args:
            func: Complex function f(z) → complex.
            path_X: Real-part of path points (1D array).
            path_Y: Imaginary-part of path points (1D array).
            component: Which component to use for Z-axis:
                       "modulus" → |f(z)|
                       "real"    → Re(f(z))
                       "imag"    → Im(f(z))

        Returns:
            (X, Y, Z) arrays ready for 3D plotting.
        """
        Z_path = path_X + 1j * path_Y

        vec_func = np.vectorize(func)
        with np.errstate(all='ignore'):
            values = vec_func(Z_path)

        if component == "real":
            Z = np.real(values)
        elif component == "imag":
            Z = np.imag(values)
        else:  # "modulus"
            Z = np.abs(values)

        # Mask invalid values
        mask = np.isfinite(Z)
        return path_X[mask], path_Y[mask], Z[mask]

    @staticmethod
    def compute_real_curve(func: Callable,
                           x_range: Tuple[float, float],
                           n_points: int = 500) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Compute a 3D space curve by mapping the real axis through f(z).

        Let z vary along the real line. For each real z, compute f(z),
        then form the 3D point (z, Re(f(z)), Im(f(z))).

        This reveals how the real axis is deformed into a space curve
        by the complex function.

        Args:
            func: Complex function f(z) → complex.
            x_range: (x_min, x_max) along the real axis.
            n_points: Number of sample points.

        Returns:
            (X, Y, Z) where:
                X = z (real input)
                Y = Re(f(z))
                Z = Im(f(z))
        """
        x = np.linspace(x_range[0], x_range[1], n_points)
        z_real = x + 0j  # complex numbers on the real axis

        vec_func = np.vectorize(func)
        with np.errstate(all='ignore'):
            values = vec_func(z_real)

        Y = np.real(values)   # Re(f(z))
        Z = np.imag(values)   # Im(f(z))

        # Remove points where function is not finite
        mask = np.isfinite(Y) & np.isfinite(Z)
        return x[mask], Y[mask], Z[mask]

    @staticmethod
    def compute_surface_grid(func: Callable,
                             X: np.ndarray,
                             Y: np.ndarray,
                             component: str = "modulus") -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Compute a full 3D surface over a rectangular grid.

        Args:
            func: Complex function f(z) → complex.
            X, Y: 2D coordinate mesh grids.
            component: "modulus", "real", or "imag".

        Returns:
            (X, Y, Z) where Z is the selected component.
        """
        Z_grid = X + 1j * Y

        vec_func = np.vectorize(func)
        with np.errstate(all='ignore'):
            values = vec_func(Z_grid)

        if component == "real":
            Z = np.real(values)
        elif component == "imag":
            Z = np.imag(values)
        else:
            Z = np.abs(values)

        mask = np.isfinite(Z)
        Z[~mask] = np.nan

        return X, Y, Z
