"""
Revision panel for applying changes to existing drafts.
Styled to match mockup design.
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QTextEdit, QPushButton, QHBoxLayout
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont


class RevisionPanel(QWidget):
    """Panel for entering revision prompts after initial generation."""
    
    apply_changes_clicked = Signal(str)  # Emits revision_prompt
    start_over_clicked = Signal()
    
    def __init__(self):
        super().__init__()
        self.init_ui()
    
    def init_ui(self):
        """Initialize the UI components."""
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(28, 20, 28, 24)
        main_layout.setSpacing(6)
        
        # Title
        title = QLabel("Refine your letter")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setWeight(QFont.Bold)
        title.setFont(title_font)
        title.setStyleSheet("color: #102a43; margin-bottom: 4px;")
        main_layout.addWidget(title)
        
        # Subtitle
        subtitle = QLabel("Request changes to improve your cover letter. Be specific about what you'd like to adjust.")
        subtitle_font = QFont()
        subtitle_font.setPointSize(11)
        subtitle.setFont(subtitle_font)
        subtitle.setStyleSheet("color: #52606d; margin-bottom: 12px;")
        main_layout.addWidget(subtitle)
        
        # Revision Prompt
        revision_label = QLabel("Revision Prompt")
        revision_label.setStyleSheet("""
            font-weight: 500;
            font-size: 12px;
            color: #243b53;
            margin-bottom: 8px;
        """)
        main_layout.addWidget(revision_label)
        
        self.revision_text = QTextEdit()
        self.revision_text.setPlaceholderText(
            "Describe how you'd like to revise the letter.\n\n"
            "Examples:\n"
            "  - Make the second paragraph more direct and mention teamwork.\n"
            "  - Make the tone slightly more professional.\n"
            "  - Reduce the letter to around 250 words."
        )
        self.revision_text.setMinimumHeight(160)
        self.revision_text.setStyleSheet("""
            QTextEdit {
                border: 1px solid #cbd2d9;
                border-radius: 8px;
                padding: 12px;
                font-size: 12px;
                font-family: 'Segoe UI', Arial, sans-serif;
                background-color: #ffffff;
                line-height: 1.5;
            }
            QTextEdit:focus {
                border: 1px solid #0f6cbd;
                background-color: #ffffff;
                outline: none;
            }
        """)
        main_layout.addWidget(self.revision_text)
        
        main_layout.addStretch()
        
        # Button layout
        button_layout = QHBoxLayout()
        button_layout.setSpacing(12)
        
        # Apply Changes Button
        self.apply_button = QPushButton("Apply Changes")
        self.apply_button.setEnabled(False)
        self.apply_button.clicked.connect(self.on_apply_clicked)
        self.apply_button.setMinimumHeight(44)
        self.apply_button.setCursor(Qt.PointingHandCursor)
        self.apply_button.setStyleSheet("""
            QPushButton {
                background-color: #0f6cbd;
                color: white;
                border: none;
                border-radius: 8px;
                font-weight: 500;
                font-size: 13px;
                padding: 10px;
            }
            QPushButton:hover:!pressed {
                background-color: #115ea3;
            }
            QPushButton:pressed {
                background-color: #0c3b6b;
                padding-top: 11px;
                padding-bottom: 9px;
            }
            QPushButton:disabled {
                background-color: #d8dee9;
                color: #7b8794;
            }
        """)
        button_layout.addWidget(self.apply_button, 1)
        
        # Start Over Button
        self.start_over_button = QPushButton("Start Over")
        self.start_over_button.clicked.connect(self.on_start_over_clicked)
        self.start_over_button.setMinimumHeight(44)
        self.start_over_button.setCursor(Qt.PointingHandCursor)
        self.start_over_button.setStyleSheet("""
            QPushButton {
                background-color: #f0f4f8;
                color: #334e68;
                border: 1px solid #cbd2d9;
                border-radius: 8px;
                font-weight: 500;
                font-size: 13px;
                padding: 10px;
            }
            QPushButton:hover:!pressed {
                background-color: #e4ebf2;
                border: 1px solid #bcccdc;
            }
            QPushButton:pressed {
                background-color: #d9e2ec;
                border: 1px solid #9fb3c8;
                padding-top: 11px;
                padding-bottom: 9px;
            }
        """)
        button_layout.addWidget(self.start_over_button, 1)
        
        main_layout.addLayout(button_layout)
        
        self.setLayout(main_layout)
        
        # Connect text changes
        self.revision_text.textChanged.connect(self.on_text_changed)
    
    def on_text_changed(self):
        """Update Apply button state based on revision text."""
        self.apply_button.setEnabled(bool(self.revision_text.toPlainText().strip()))
    
    def on_apply_clicked(self):
        """Emit signal with revision prompt."""
        revision_prompt = self.revision_text.toPlainText()
        self.apply_changes_clicked.emit(revision_prompt)
    
    def on_start_over_clicked(self):
        """Emit signal to reset the app."""
        self.start_over_clicked.emit()
    
    def clear(self):
        """Clear the revision text."""
        self.revision_text.clear()
    
    def lock(self):
        """Lock the panel during revision processing."""
        self.revision_text.setEnabled(False)
        self.apply_button.setEnabled(False)
    
    def unlock(self):
        """Unlock the panel."""
        self.revision_text.setEnabled(True)
        self.on_text_changed()
