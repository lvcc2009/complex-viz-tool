"""
Vectorized complex function evaluator using NumPy.

Evaluates a parsed complex function on a mesh grid, handling
singularities (NaN, Inf) gracefully.
"""

import numpy as np
from typing import Callable, Optional


class ComplexResult:
    """Result of complex function evaluation on a grid."""

    def __init__(self, values: np.ndarray, mask: np.ndarray):
        """
        Args:
            values: Complex-valued array of shape (rows, cols).
            mask: Boolean array, True where values are valid (finite).
        """
        self.values = values
        self.mask = mask

    @property
    def valid_count(self) -> int:
        return int(np.sum(self.mask))

    @property
    def total_count(self) -> int:
        return self.mask.size


class ComplexEvaluator:
    """Evaluate complex functions on mesh grids using NumPy vectorization."""

    @staticmethod
    def evaluate(func: Callable, X: np.ndarray, Y: np.ndarray,
                 c: Optional[float] = None) -> ComplexResult:
        """
        Evaluate function f(z) or f(z, c) on a grid.

        Args:
            func: Callable f(z) -> complex or f(z, c) -> complex.
            X: Real part coordinate grid (2D).
            Y: Imaginary part coordinate grid (2D).
            c: Optional parameter value for parametric functions.

        Returns:
            ComplexResult with values and validity mask.
        """
        # Build complex grid Z = X + iY
        Z = X + 1j * Y
        shape = Z.shape

        # Safe wrapper: catch Python-level errors (e.g. ZeroDivisionError
        # for complex division) that np.errstate cannot suppress.
        def _safe_eval(z):
            try:
                return func(z) if c is None else func(z, c)
            except (ZeroDivisionError, OverflowError, ValueError):
                return complex(np.nan, np.nan)

        # Vectorize the function with safety net
        vec_func = np.vectorize(_safe_eval)

        # Evaluate — suppress NumPy-level warnings for divide-by-zero etc.
        with np.errstate(all='ignore'):
            values = vec_func(Z)

        # Ensure complex type
        values = np.asarray(values, dtype=complex)

        # Build validity mask: finite real AND finite imag
        mask = np.isfinite(values.real) & np.isfinite(values.imag)

        return ComplexResult(values=values, mask=mask)
