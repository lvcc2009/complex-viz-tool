"""
Complex Function Visualization Tool (复变函数可视化工具)

An interactive desktop application for exploring the geometry
and structure of complex functions.

Usage:
    python main.py
"""

import sys
from PyQt5.QtWidgets import QApplication
from ui.main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("ComplexVizTool")
    app.setOrganizationName("ComplexViz")

    # Global application stylesheet (dark theme foundation)
    app.setStyleSheet("""
        QMainWindow {
            background-color: #141428;
        }
        QWidget {
            background-color: #1a1a2e;
            color: #c8c8dc;
        }
        QToolTip {
            background-color: #2a2a4a;
            color: #e0e0f0;
            border: 1px solid #5b8cb8;
            padding: 4px;
            font-size: 10px;
        }
    """)

    window = MainWindow()
    window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
