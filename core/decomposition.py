"""
Surface decomposition engine for complex functions.

Separates a complex function into its real and imaginary parts,
generating two 3D surface datasets for side-by-side comparison.
Useful for observing Cauchy-Riemann structure and singularity distribution.
"""

import numpy as np
from typing import Tuple


class DecompositionEngine:
    """Split complex function values into real/imaginary surface pairs."""

    @staticmethod
    def compute(values: np.ndarray,
                X: np.ndarray,
                Y: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """
        Decompose complex values into real and imaginary surface data.

        Args:
            values: Complex-valued array (from evaluator).
            X, Y: Coordinate grids.

        Returns:
            (X, Y, Z_real, Z_imag) — ready for 3D surface rendering.
            NaN values mark singularities.
        """
        Z_real = np.real(values).astype(np.float64)
        Z_imag = np.imag(values).astype(np.float64)

        # Mark singularities (non-finite points) as NaN
        mask = np.isfinite(values.real) & np.isfinite(values.imag)

        Z_real_out = np.where(mask, Z_real, np.nan)
        Z_imag_out = np.where(mask, Z_imag, np.nan)

        return X, Y, Z_real_out, Z_imag_out
