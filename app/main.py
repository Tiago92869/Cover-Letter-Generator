"""
Main entry point for the Cover Letter Generator application.
"""

import sys
from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import QApplication
from app.ui.main_window import MainWindow


def main():
    """Initialize and run the application."""
    app = QApplication(sys.argv)

    # Force a light application palette regardless of OS theme.
    app.setStyle("Fusion")
    palette = QPalette()
    palette.setColor(QPalette.Window, QColor("#ffffff"))
    palette.setColor(QPalette.WindowText, QColor("#1a1a1a"))
    palette.setColor(QPalette.Base, QColor("#ffffff"))
    palette.setColor(QPalette.AlternateBase, QColor("#f8f9fa"))
    palette.setColor(QPalette.Text, QColor("#1a1a1a"))
    palette.setColor(QPalette.Button, QColor("#f8f9fa"))
    palette.setColor(QPalette.ButtonText, QColor("#1a1a1a"))
    palette.setColor(QPalette.Highlight, QColor("#0078d4"))
    palette.setColor(QPalette.HighlightedText, QColor("#ffffff"))
    app.setPalette(palette)

    app.setStyleSheet(
        "QWidget { background-color: #ffffff; color: #1a1a1a; }"
        "QToolTip { background-color: #ffffff; color: #1a1a1a; border: 1px solid #d0d0d0; }"
    )
    
    # Create and show main window
    window = MainWindow()
    window.show()
    
    # Run event loop
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
