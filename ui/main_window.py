"""
Main application window for the Complex Function Visualization Tool.

Orchestrates the input panel, plot canvas, and status bar.
Coordinates the signal/slot chain: input → compute → render.
"""

import json
import os
import numpy as np

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QStatusBar, QLabel,
    QMessageBox, QSplitter
)

from ui.input_panel import (
    InputPanel, MODE_DOMAIN_COLORING, MODE_SURFACE_3D,
    MODE_DECOMPOSITION, MODE_ANIMATION
)
from ui.plot_canvas import PlotCanvas
from ui.theme import apply_theme

from core.parser import FunctionParser
from core.evaluator import ComplexEvaluator
from core.mesh import MeshGenerator
from core.domain_coloring import DomainColoringEngine
from core.contour import ContourCalculator
from core.surface_3d import Surface3DEngine
from core.decomposition import DecompositionEngine
from core.animation import AnimationEngine


# Path to config
_CONFIG_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)),
                            "resources", "config.json")


class MainWindow(QMainWindow):
    """Main window of the Complex Function Visualization Tool."""

    def __init__(self):
        super().__init__()
        self._config = self._load_config()
        self._current_mode = MODE_DOMAIN_COLORING
        self._parametric_func = None  # For animation mode
        self._animation_frames = []   # Pre-computed frames
        self._anim_frame_idx = 0

        self.setWindowTitle("复变函数可视化工具 — Complex Function Visualizer")
        self.setMinimumSize(1100, 700)

        apply_theme()
        self._setup_ui()
        self._connect_signals()

    # ------------------------------------------------------------------
    # UI Setup
    # ------------------------------------------------------------------

    def _setup_ui(self):
        """Build the main window layout."""
        central = QWidget()
        self.setCentralWidget(central)
        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Splitter for resizable panels
        splitter = QSplitter(Qt.Horizontal)

        # Left: Input panel
        self.input_panel = InputPanel()
        self.input_panel.setMinimumWidth(260)
        self.input_panel.setMaximumWidth(380)
        splitter.addWidget(self.input_panel)

        # Right: Plot canvas
        self.canvas = PlotCanvas(self, width=8, height=6, dpi=100)
        splitter.addWidget(self.canvas)

        # Proportional sizing
        splitter.setStretchFactor(0, 0)  # Input panel: fixed
        splitter.setStretchFactor(1, 1)  # Canvas: stretches
        splitter.setSizes([280, 820])

        layout.addWidget(splitter)

        # Status bar
        self.status_bar = QStatusBar()
        self.status_bar.setStyleSheet(
            "QStatusBar { background-color: #141428; color: #8888aa; "
            "border-top: 1px solid #3a3a5e; font-size: 10px; }"
        )
        self.coord_label = QLabel("就绪 — 输入表达式并点击生成")
        self.coord_label.setStyleSheet("color: #8888aa; padding: 2px 8px;")
        self.status_bar.addWidget(self.coord_label)
        self.setStatusBar(self.status_bar)

    def _connect_signals(self):
        """Wire up signals and slots."""
        self.input_panel.generate_clicked.connect(self._on_generate)
        self.input_panel.mode_changed.connect(self._on_mode_changed)
        self.input_panel.parameter_changed.connect(self._on_param_changed)
        self.input_panel.preset_selected.connect(self._on_preset_selected)
        self.canvas.coordinate_hovered.connect(self._on_coordinate_hovered)

    # ------------------------------------------------------------------
    # Signal Handlers
    # ------------------------------------------------------------------

    def _on_generate(self):
        """Handle 'Generate' button click: parse → evaluate → render."""
        expr = self.input_panel.expression()
        if not expr:
            self._show_status("请输入函数表达式", error=True)
            return

        self.input_panel.clear_error()

        # --- Parse ---
        result = FunctionParser.parse(expr)
        if not result.success:
            self.input_panel.show_error(result.error)
            self._show_status(f"解析失败: {result.error}", error=True)
            return

        func = result.func
        is_parametric = result.is_parametric
        mode = self.input_panel.mode()

        # If function is parametric but not in animation mode, warn
        if is_parametric and mode != MODE_ANIMATION:
            self._show_status("提示: 含参函数请在「截面动画模式」下使用以调节参数 c", error=False)

        self._show_status("正在计算...")

        try:
            if mode == MODE_DOMAIN_COLORING:
                self._render_domain_coloring(func, is_parametric)
            elif mode == MODE_SURFACE_3D:
                self._render_surface_3d(func, is_parametric)
            elif mode == MODE_DECOMPOSITION:
                self._render_decomposition(func, is_parametric)
            elif mode == MODE_ANIMATION:
                self._render_animation(func, is_parametric)

        except Exception as e:
            self._show_status(f"计算出错: {str(e)}", error=True)

    def _on_mode_changed(self, mode: str):
        """Handle visualization mode switch."""
        self._current_mode = mode
        self._show_status(f"模式切换: {self.input_panel.mode_selector.currentText()}")

    def _on_param_changed(self, c: float):
        """Handle parameter slider change in animation mode."""
        if self._current_mode != MODE_ANIMATION or not self._parametric_func:
            return

        # Find the closest pre-computed frame
        if self._animation_frames:
            # Map c ∈ [0.5, 2.0] to frame index
            c_min, c_max = 0.5, 2.0
            idx = int((c - c_min) / (c_max - c_min) * (len(self._animation_frames) - 1))
            idx = max(0, min(idx, len(self._animation_frames) - 1))

            frame = self._animation_frames[idx]
            self.canvas.render_coloring(
                frame['image'],
                extent=frame['extent'],
                title=f"f(z) = {self.input_panel.expression()}  (c = {c:.2f})"
            )
            self._show_status(f"参数 c = {c:.2f}")

    def _on_preset_selected(self, expr: str):
        """Handle preset function selection."""
        self._show_status(f"已选择预设: {expr}")

    def _on_coordinate_hovered(self, x: float, y: float, info: str):
        """Show hovered coordinate in status bar."""
        self.coord_label.setText(info)

    # ------------------------------------------------------------------
    # Rendering dispatchers
    # ------------------------------------------------------------------

    def _render_domain_coloring(self, func, is_parametric: bool):
        """Render domain coloring mode."""
        cfg = self._config
        res = cfg["grid"]["default_resolution"]
        x_range = tuple(cfg["grid"]["x_range"])
        y_range = tuple(cfg["grid"]["y_range"])

        X, Y = MeshGenerator.rectangular_grid(x_range, y_range, res)

        c_val = self.input_panel.parameter_value() if is_parametric else None
        result = ComplexEvaluator.evaluate(func, X, Y, c_val)

        coloring = DomainColoringEngine.compute_with_grid(
            result.values, X, Y,
            grid_spacing=max(1, res // 40),
            saturation=cfg["coloring"]["saturation"]
        )

        # Compute optional contours
        n_phase = cfg["contour"]["phase_lines"]
        n_mod = cfg["contour"]["modulus_lines"]
        contours_phase = ContourCalculator.phase_contours(result.values, X, Y, n_phase)
        contours_modulus = ContourCalculator.modulus_contours(result.values, X, Y, n_mod)

        expr = self.input_panel.expression()
        self.canvas.render_coloring(
            coloring.rgb_image,
            extent=coloring.extent,
            title=f"f(z) = {expr}  —  颜色域映射",
            contours_phase=contours_phase,
            contours_modulus=contours_modulus,
        )
        self._show_status(
            f"渲染完成: f(z) = {expr}  |  网格 {res}×{res}  |  有效点 {result.valid_count}/{result.total_count}"
        )

    def _render_surface_3d(self, func, is_parametric: bool):
        """Render the real-axis space curve: (z, Re(f(z)), Im(f(z)))."""
        cfg = self._config
        n_pts = cfg["path"]["default_points"]
        x_range = tuple(cfg["grid"]["x_range"])
        c_val = self.input_panel.parameter_value() if is_parametric else None

        # Wrap parametric function if needed
        if is_parametric and c_val is not None:
            actual_func = lambda z: func(z, c_val)
        else:
            actual_func = func

        # Compute the real-axis space curve
        X, Y, Z = Surface3DEngine.compute_real_curve(actual_func, x_range, n_pts)

        expr = self.input_panel.expression()
        title = f"f(z) = {expr}  —  实轴空间曲线"
        if is_parametric:
            title += f"  (c = {self.input_panel.parameter_value():.2f})"

        self.canvas.render_real_curve(X, Y, Z, title=title)
        self._show_status(
            f"渲染完成: f(z) = {expr}  —  实轴空间曲线 ({len(X)} 有效点)"
        )

    def _render_decomposition(self, func, is_parametric: bool):
        """Render real/imaginary surface decomposition."""
        cfg = self._config
        res = cfg["grid"]["default_resolution"]
        x_range = tuple(cfg["grid"]["x_range"])
        y_range = tuple(cfg["grid"]["y_range"])

        X, Y = MeshGenerator.rectangular_grid(x_range, y_range, res)
        c_val = self.input_panel.parameter_value() if is_parametric else None
        result = ComplexEvaluator.evaluate(func, X, Y, c_val)

        Z_real = np.real(result.values)
        Z_imag = np.imag(result.values)
        Z_real[~result.mask] = np.nan
        Z_imag[~result.mask] = np.nan

        expr = self.input_panel.expression()
        self.canvas.render_decomposition(
            X, Y, Z_real, Z_imag,
            title=f"f(z) = {expr}  —  实部 / 虚部曲面拆分"
        )
        self._show_status(
            f"渲染完成: f(z) = {expr}  —  双曲面拆分"
        )

    def _render_animation(self, func, is_parametric: bool):
        """Pre-compute animation frames and show the first one."""
        cfg = self._config
        res = cfg["grid"]["default_resolution"]
        x_range = tuple(cfg["grid"]["x_range"])
        y_range = tuple(cfg["grid"]["y_range"])
        n_frames = cfg["animation"]["default_frames"]
        c_range = tuple(cfg["animation"]["c_range"])
        saturation = cfg["coloring"]["saturation"]

        if not is_parametric:
            self._show_status("提示: 当前函数不含参数 c，动画模式将无变化", error=False)
            self._parametric_func = None
            self._animation_frames = []
            return

        self._parametric_func = func

        X, Y = MeshGenerator.rectangular_grid(x_range, y_range, res)
        c_values = np.linspace(c_range[0], c_range[1], n_frames)

        self._show_status(f"正在生成 {n_frames} 帧动画...")

        frames = AnimationEngine.generate_frames(
            func, X, Y, c_values,
            saturation=saturation,
            grid_spacing=max(1, res // 40)
        )

        self._animation_frames = frames

        if frames:
            # Show first frame
            c = self.input_panel.parameter_value()
            self._on_param_changed(c)

        self._show_status(f"动画就绪: {len(frames)} 帧  |  拖动滑块调节参数 c")

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _show_status(self, message: str, error: bool = False):
        """Update status bar with a message."""
        color = "#ff8888" if error else "#8888aa"
        self.coord_label.setStyleSheet(f"color: {color}; padding: 2px 8px;")
        self.coord_label.setText(message)

    @staticmethod
    def _load_config() -> dict:
        """Load configuration from JSON file."""
        try:
            with open(_CONFIG_PATH, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {
                "grid": {"default_resolution": 500, "x_range": [-2, 2], "y_range": [-2, 2]},
                "coloring": {"brightness_mapping": "log", "saturation": 1.0},
                "contour": {"phase_lines": 12, "modulus_lines": 8},
                "animation": {"default_frames": 60, "c_range": [0.5, 2.0]},
                "path": {"default_points": 500},
            }
