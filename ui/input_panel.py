"""
Input panel widget for complex function visualization.

Provides function expression input, visualization mode selection,
parameter controls (slider), and preset function shortcuts.
"""

import json
import os
from PyQt5.QtCore import pyqtSignal
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QComboBox, QPushButton, QSlider,
    QGroupBox, QFrame, QScrollArea
)
from PyQt5.QtGui import QFont


# Path to presets JSON
_PRESETS_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)),
                             "resources", "presets.json")

# Visualization mode identifiers
MODE_DOMAIN_COLORING = "domain_coloring"
MODE_SURFACE_3D = "surface_3d"
MODE_DECOMPOSITION = "decomposition"
MODE_ANIMATION = "animation"

MODE_LABELS = {
    MODE_DOMAIN_COLORING: "颜色域映射法",
    MODE_SURFACE_3D: "三维曲面法",
    MODE_DECOMPOSITION: "双曲面拆分法",
    MODE_ANIMATION: "截面动画模式",
}


class InputPanel(QWidget):
    """
    Left-side input panel for the complex visualization tool.

    Signals:
        generate_clicked: Emitted when the user clicks "Generate".
        mode_changed(str): Emitted when visualization mode changes.
        parameter_changed(float): Emitted when the animation parameter slider moves.
        preset_selected(str): Emitted when a preset function is selected.
    """

    generate_clicked = pyqtSignal()
    mode_changed = pyqtSignal(str)
    parameter_changed = pyqtSignal(float)
    preset_selected = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._presets = []
        self._setup_ui()
        self._load_presets()

    def _setup_ui(self):
        """Build the panel layout."""
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(12, 12, 12, 12)

        # --- Title ---
        title = QLabel("复变函数可视化")
        title.setFont(QFont("sans-serif", 14, QFont.Bold))
        title.setStyleSheet("color: #7eb8c9; padding-bottom: 4px;")
        layout.addWidget(title)

        # Separator
        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet("color: #3a3a5e;")
        layout.addWidget(sep)

        # --- Mode selector ---
        mode_group = QGroupBox("可视化模式")
        mode_group.setStyleSheet(_group_style())
        mode_layout = QVBoxLayout(mode_group)

        self.mode_selector = QComboBox()
        self.mode_selector.setStyleSheet(_combo_style())
        for mode_id, label in MODE_LABELS.items():
            self.mode_selector.addItem(label, mode_id)
        self.mode_selector.currentIndexChanged.connect(self._on_mode_changed)
        mode_layout.addWidget(self.mode_selector)

        layout.addWidget(mode_group)

        # --- Expression input ---
        expr_group = QGroupBox("函数表达式")
        expr_group.setStyleSheet(_group_style())
        expr_layout = QVBoxLayout(expr_group)

        hint = QLabel("使用 z 表示复变量，例如: z**2 + 1, exp(z), 1/z")
        hint.setStyleSheet("color: #8888aa; font-size: 9px;")
        hint.setWordWrap(True)
        expr_layout.addWidget(hint)

        self.expr_input = QLineEdit()
        self.expr_input.setPlaceholderText("输入函数表达式...")
        self.expr_input.setStyleSheet(_input_style())
        self.expr_input.returnPressed.connect(self.generate_clicked.emit)
        expr_layout.addWidget(self.expr_input)

        layout.addWidget(expr_group)

        # --- Parameter slider (for animation mode) ---
        param_group = QGroupBox("参数调节")
        param_group.setStyleSheet(_group_style())
        param_layout = QVBoxLayout(param_group)

        self.param_label = QLabel("参数 c: 1.00")
        self.param_label.setStyleSheet("color: #c8c8dc; font-size: 10px;")
        param_layout.addWidget(self.param_label)

        self.param_slider = QSlider()
        self.param_slider.setOrientation(1)  # Horizontal
        self.param_slider.setMinimum(5)
        self.param_slider.setMaximum(200)
        self.param_slider.setValue(100)
        self.param_slider.setStyleSheet(_slider_style())
        self.param_slider.valueChanged.connect(self._on_param_changed)
        self.param_slider.setEnabled(False)
        param_layout.addWidget(self.param_slider)

        # Min / Max labels below slider
        range_layout = QHBoxLayout()
        self.range_min = QLabel("0.50")
        self.range_max = QLabel("2.00")
        self.range_min.setStyleSheet("color: #8888aa; font-size: 9px;")
        self.range_max.setStyleSheet("color: #8888aa; font-size: 9px;")
        range_layout.addWidget(self.range_min)
        range_layout.addStretch()
        range_layout.addWidget(self.range_max)
        param_layout.addLayout(range_layout)

        layout.addWidget(param_group)

        # --- Generate button ---
        self.generate_btn = QPushButton("生 成")
        self.generate_btn.setStyleSheet(_button_style())
        self.generate_btn.setMinimumHeight(36)
        self.generate_btn.clicked.connect(self.generate_clicked.emit)
        layout.addWidget(self.generate_btn)

        # --- Presets ---
        presets_group = QGroupBox("预设示例")
        presets_group.setStyleSheet(_group_style())
        self.presets_layout = QVBoxLayout(presets_group)
        layout.addWidget(presets_group)

        layout.addStretch()

    def _load_presets(self):
        """Load preset functions from JSON file."""
        try:
            with open(_PRESETS_PATH, 'r', encoding='utf-8') as f:
                data = json.load(f)
            self._presets = data.get("presets", [])
        except (FileNotFoundError, json.JSONDecodeError):
            self._presets = []

        for preset in self._presets:
            btn = QPushButton(f"{preset['name']}  —  {preset['desc']}")
            btn.setStyleSheet(_preset_btn_style())
            btn.setToolTip(f"点击填入: {preset['expr']}")
            btn.clicked.connect(lambda checked, p=preset: self._on_preset(p))
            self.presets_layout.addWidget(btn)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def expression(self) -> str:
        return self.expr_input.text().strip()

    def set_expression(self, expr: str):
        self.expr_input.setText(expr)

    def mode(self) -> str:
        return self.mode_selector.currentData()

    def parameter_value(self) -> float:
        """Convert slider position to parameter value c."""
        val = self.param_slider.value() / 100.0
        return round(val, 4)

    def set_parameter_enabled(self, enabled: bool):
        """Enable or disable the parameter slider."""
        self.param_slider.setEnabled(enabled)
        self.param_label.setVisible(enabled)
        self.range_min.setVisible(enabled)
        self.range_max.setVisible(enabled)

    def show_error(self, message: str):
        """Briefly highlight the input field to indicate an error."""
        self.expr_input.setStyleSheet(_input_error_style())
        self.expr_input.setToolTip(message)

    def clear_error(self):
        """Restore normal input field style."""
        self.expr_input.setStyleSheet(_input_style())
        self.expr_input.setToolTip("")

    # ------------------------------------------------------------------
    # Signal handlers (internal)
    # ------------------------------------------------------------------

    def _on_mode_changed(self, idx: int):
        mode = self.mode_selector.currentData()
        self.mode_changed.emit(mode)

        # Show/hide parameter slider for animation mode
        self.set_parameter_enabled(mode == MODE_ANIMATION)

    def _on_param_changed(self, val: int):
        c = val / 100.0
        self.param_label.setText(f"参数 c: {c:.2f}")
        self.parameter_changed.emit(c)

    def _on_preset(self, preset: dict):
        """Fill the expression input with a preset function."""
        self.set_expression(preset["expr"])
        self.preset_selected.emit(preset["expr"])


# ------------------------------------------------------------------
# Stylesheet helpers
# ------------------------------------------------------------------

def _group_style() -> str:
    return """
        QGroupBox {
            font-size: 11px;
            font-weight: bold;
            color: #aab8dc;
            border: 1px solid #3a3a5e;
            border-radius: 4px;
            margin-top: 8px;
            padding-top: 12px;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 4px;
        }
    """


def _input_style() -> str:
    return """
        QLineEdit {
            background-color: #2a2a4a;
            color: #e0e0f0;
            border: 1px solid #4a4a6e;
            border-radius: 3px;
            padding: 6px 8px;
            font-size: 13px;
            font-family: "Consolas", "Courier New", monospace;
        }
        QLineEdit:focus {
            border-color: #5b8cb8;
        }
    """


def _input_error_style() -> str:
    return """
        QLineEdit {
            background-color: #4a2a2a;
            color: #ffaaaa;
            border: 1px solid #cc5555;
            border-radius: 3px;
            padding: 6px 8px;
            font-size: 13px;
        }
    """


def _combo_style() -> str:
    return """
        QComboBox {
            background-color: #2a2a4a;
            color: #e0e0f0;
            border: 1px solid #4a4a6e;
            border-radius: 3px;
            padding: 5px 8px;
            font-size: 12px;
        }
        QComboBox:hover {
            border-color: #5b8cb8;
        }
        QComboBox::drop-down {
            border: none;
            width: 20px;
        }
        QComboBox QAbstractItemView {
            background-color: #2a2a4a;
            color: #e0e0f0;
            selection-background-color: #3a5a7a;
            border: 1px solid #4a4a6e;
        }
    """


def _button_style() -> str:
    return """
        QPushButton {
            background-color: #3a5a7a;
            color: #e0e0f0;
            border: 1px solid #5b8cb8;
            border-radius: 3px;
            padding: 6px 16px;
            font-size: 13px;
            font-weight: bold;
        }
        QPushButton:hover {
            background-color: #4a6a8a;
        }
        QPushButton:pressed {
            background-color: #2a4a6a;
        }
    """


def _preset_btn_style() -> str:
    return """
        QPushButton {
            background-color: transparent;
            color: #8888cc;
            border: 1px solid #3a3a5e;
            border-radius: 3px;
            padding: 4px 8px;
            font-size: 10px;
            text-align: left;
        }
        QPushButton:hover {
            background-color: #2a2a4a;
            color: #aaaadd;
            border-color: #5b8cb8;
        }
    """


def _slider_style() -> str:
    return """
        QSlider::groove:horizontal {
            background: #2a2a4a;
            height: 6px;
            border-radius: 3px;
        }
        QSlider::handle:horizontal {
            background: #5b8cb8;
            width: 14px;
            height: 14px;
            margin: -4px 0;
            border-radius: 7px;
        }
        QSlider::handle:horizontal:hover {
            background: #7ba8d8;
        }
        QSlider::sub-page:horizontal {
            background: #3a5a7a;
            border-radius: 3px;
        }
    """
