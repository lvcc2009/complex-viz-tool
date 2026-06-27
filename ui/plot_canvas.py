"""
Matplotlib canvas wrapper for complex function visualization.

Supports both 2D (domain coloring) and 3D (surface) rendering modes.
Handles mouse events: hover coordinates, scroll zoom, drag rotation.
"""

import numpy as np
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from PyQt5.QtCore import pyqtSignal
from PyQt5.QtWidgets import QSizePolicy


class PlotCanvas(FigureCanvasQTAgg):
    """
    Matplotlib canvas embedded in a PyQt5 widget.

    Dynamically manages 2D/3D axes — destroying and recreating them
    when the visualization mode changes.
    """

    coordinate_hovered = pyqtSignal(float, float, str)  # x, y, f_val_str

    def __init__(self, parent=None, width=8, height=6, dpi=100):
        self.fig = Figure(figsize=(width, height), dpi=dpi)
        self.axes = None
        self._is_3d = False

        super().__init__(self.fig)
        self.setParent(parent)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.updateGeometry()

        # Connect mouse events
        self.mpl_connect("motion_notify_event", self._on_mouse_move)
        self.mpl_connect("scroll_event", self._on_scroll)

        # Initial 2D axes
        self._init_2d()

    # ------------------------------------------------------------------
    # Axes management
    # ------------------------------------------------------------------

    def _init_2d(self):
        """Create fresh 2D axes, discarding any existing axes."""
        self._clear_axes()
        self.axes = self.fig.add_subplot(111)
        self._is_3d = False
        self._style_2d()

    def _init_3d(self):
        """Create fresh 3D axes, discarding any existing axes."""
        self._clear_axes()
        self.axes = self.fig.add_subplot(111, projection='3d')
        self._is_3d = True
        self._style_3d()

    def _clear_axes(self):
        """Remove all axes from the figure."""
        self.fig.clear()

    def _style_2d(self):
        """Apply 2D axis styling."""
        self.axes.set_facecolor("#1a1a2e")
        self.axes.tick_params(colors="#c8c8dc", labelsize=8)
        self.axes.set_xlabel("Re(z)", color="#c8c8dc", fontsize=9)
        self.axes.set_ylabel("Im(z)", color="#c8c8dc", fontsize=9)
        self.axes.set_aspect('equal')
        self.axes.grid(True, color="#3a3a5e", alpha=0.3, linestyle="--", linewidth=0.5)

    def _style_3d(self):
        """Apply 3D axis styling."""
        self.axes.set_facecolor("#1a1a2e")
        self.axes.tick_params(colors="#c8c8dc", labelsize=7)
        self.axes.set_xlabel("Re(z)", color="#c8c8dc", fontsize=9)
        self.axes.set_ylabel("Im(z)", color="#c8c8dc", fontsize=9)
        self.axes.set_zlabel("|f(z)|", color="#c8c8dc", fontsize=9)
        self.axes.grid(True, color="#3a3a5e", alpha=0.2)

    def ensure_2d(self):
        """Guarantee 2D axes exist."""
        if self._is_3d or self.axes is None:
            self._init_2d()

    def ensure_3d(self):
        """Guarantee 3D axes exist."""
        if not self._is_3d or self.axes is None:
            self._init_3d()

    # ------------------------------------------------------------------
    # Rendering methods
    # ------------------------------------------------------------------

    def render_coloring(self, rgb_image: np.ndarray,
                        extent: tuple,
                        title: str = "",
                        contours_phase=None,
                        contours_modulus=None):
        """
        Render a domain-colored image.

        Args:
            rgb_image: (H, W, 3) uint8 RGB image.
            extent: [x_min, x_max, y_min, y_max] for imshow.
            title: Plot title.
            contours_phase: Optional ContourSet for phase contours.
            contours_modulus: Optional ContourSet for modulus contours.
        """
        self.ensure_2d()
        self.axes.clear()
        self._style_2d()

        self.axes.imshow(rgb_image, extent=extent, origin='lower',
                         aspect='auto', interpolation='bilinear')

        # Overlay contours
        if contours_phase is not None:
            for path in contours_phase.paths:
                self.axes.plot(path[:, 0], path[:, 1],
                               color='white', linewidth=0.6, alpha=0.7)

        if contours_modulus is not None:
            for path in contours_modulus.paths:
                self.axes.plot(path[:, 0], path[:, 1],
                               color='black', linewidth=0.8, alpha=0.6)

        if title:
            self.axes.set_title(title, color="#c8c8dc", fontsize=11)

        self.fig.tight_layout()
        self.draw()

    def render_surface_3d(self, X: np.ndarray, Y: np.ndarray, Z: np.ndarray,
                          title: str = "", cmap_name: str = "viridis"):
        """
        Render a 3D surface.

        Args:
            X, Y: Coordinate arrays.
            Z: Height values (e.g., |f(z)|).
            title: Plot title.
            cmap_name: Matplotlib colormap name.
        """
        self.ensure_3d()
        self.axes.clear()
        self._style_3d()

        self.axes.plot_surface(X, Y, Z, cmap=cmap_name,
                               alpha=0.85, linewidth=0, antialiased=True)

        if title:
            self.axes.set_title(title, color="#c8c8dc", fontsize=11)

        self.fig.tight_layout()
        self.draw()

    def render_trajectory_3d(self, path_X: np.ndarray, path_Y: np.ndarray,
                             Z: np.ndarray,
                             title: str = ""):
        """(Legacy) Render a 3D curve along a 2D path in the complex plane."""
        self.ensure_3d()
        self.axes.clear()
        self._style_3d()
        self.axes.plot3D(path_X, path_Y, Z, color='#5b8cb8', linewidth=1.5)
        self.axes.scatter3D(path_X, path_Y, Z, c=Z, cmap='cool',
                            s=2, alpha=0.6)
        if title:
            self.axes.set_title(title, color="#c8c8dc", fontsize=11)
        self.fig.tight_layout()
        self.draw()

    def render_real_curve(self, X: np.ndarray, Y: np.ndarray, Z: np.ndarray,
                          title: str = ""):
        """
        Render the real-axis space curve (z, Re(f(z)), Im(f(z))).

        Args:
            X: Real z values (1D).
            Y: Re(f(z)) values.
            Z: Im(f(z)) values.
            title: Plot title.
        """
        self.ensure_3d()
        self.axes.clear()

        # Custom axis labels for this mode
        self.axes.set_facecolor("#1a1a2e")
        self.axes.tick_params(colors="#c8c8dc", labelsize=7)
        self.axes.set_xlabel("z (实轴)", color="#c8c8dc", fontsize=9)
        self.axes.set_ylabel("Re(f(z))", color="#4a90d9", fontsize=9)
        self.axes.set_zlabel("Im(f(z))", color="#7eb8c9", fontsize=9)
        self.axes.grid(True, color="#3a3a5e", alpha=0.2)

        # Color by arc length along the curve for visual continuity
        t = np.linspace(0, 1, len(X))
        self.axes.scatter3D(X, Y, Z, c=t, cmap='cool',
                            s=4, alpha=0.8)

        if title:
            self.axes.set_title(title, color="#c8c8dc", fontsize=11)

        self.fig.tight_layout()
        self.draw()

    def render_decomposition(self, X: np.ndarray, Y: np.ndarray,
                             Z_real: np.ndarray, Z_imag: np.ndarray,
                             title: str = ""):
        """
        Render two subplots: real part and imaginary part surfaces.

        Args:
            X, Y: Coordinate grids.
            Z_real, Z_imag: Real and imaginary part height values.
            title: Overall title.
        """
        self._clear_axes()
        self._is_3d = True

        ax1 = self.fig.add_subplot(121, projection='3d')
        ax2 = self.fig.add_subplot(122, projection='3d')

        # Real part
        ax1.plot_surface(X, Y, Z_real, cmap='Blues',
                         alpha=0.85, linewidth=0, antialiased=True)
        ax1.set_title("Re(f(z))", color="#4a90d9", fontsize=10)
        ax1.set_facecolor("#1a1a2e")
        ax1.tick_params(colors="#c8c8dc", labelsize=6)

        # Imaginary part
        ax2.plot_surface(X, Y, Z_imag, cmap='GnBu',
                         alpha=0.85, linewidth=0, antialiased=True)
        ax2.set_title("Im(f(z))", color="#7eb8c9", fontsize=10)
        ax2.set_facecolor("#1a1a2e")
        ax2.tick_params(colors="#c8c8dc", labelsize=6)

        if title:
            self.fig.suptitle(title, color="#c8c8dc", fontsize=11)

        # Store the primary axes reference (first subplot)
        self.axes = ax1

        self.fig.tight_layout()
        self.draw()

    def clear(self):
        """Clear the canvas."""
        self.fig.clear()
        self.draw()

    # ------------------------------------------------------------------
    # Mouse interaction
    # ------------------------------------------------------------------

    def _on_mouse_move(self, event):
        """Emit coordinate when mouse hovers over the plot."""
        if event.inaxes != self.axes or self._is_3d:
            return

        x, y = event.xdata, event.ydata
        if x is None or y is None:
            return

        # Format coordinate info
        z = complex(x, y)
        info = f"z = {z.real:.4f} {'+' if z.imag >= 0 else '-'} {abs(z.imag):.4f}i"
        self.coordinate_hovered.emit(x, y, info)

    def _on_scroll(self, event):
        """Handle scroll wheel for zooming (2D) or view adjustment (3D)."""
        if self.axes is None:
            return

        if not self._is_3d and event.inaxes == self.axes:
            scale = 0.9 if event.button == 'up' else 1.1
            xlim = self.axes.get_xlim()
            ylim = self.axes.get_ylim()
            x_mid = (xlim[0] + xlim[1]) / 2
            y_mid = (ylim[0] + ylim[1]) / 2
            x_range = (xlim[1] - xlim[0]) * scale / 2
            y_range = (ylim[1] - ylim[0]) * scale / 2
            self.axes.set_xlim(x_mid - x_range, x_mid + x_range)
            self.axes.set_ylim(y_mid - y_range, y_mid + y_range)
            self.draw()
