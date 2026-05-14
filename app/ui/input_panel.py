"""
Input panel for job description and notes (initial generation phase).
Styled to match mockup design.
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTextEdit, QPushButton, QLineEdit, QColorDialog, QToolButton
)
from PySide6.QtCore import Qt, Signal, QTimer, QElapsedTimer
from PySide6.QtGui import QFont


class InputPanel(QWidget):
    """Panel for entering job description and notes before generation."""
    
    generate_clicked = Signal(str, str)  # Emits (job_description, notes)
    
    def __init__(self):
        super().__init__()
        self._default_generate_text = "Generate Letter"
        self._generating_base_message = "Generation in progress..."
        self._dot_count = 0
        self._is_generating = False

        self._generating_timer = QTimer(self)
        self._generating_timer.setInterval(500)
        self._generating_timer.timeout.connect(self._update_generating_ui)

        self._elapsed_timer = QElapsedTimer()
        self.init_ui()
    
    def init_ui(self):
        """Initialize the UI components."""
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(28, 20, 28, 24)
        main_layout.setSpacing(6)

        self.setStyleSheet(
            "QWidget { background-color: #ffffff; }"
            "QLabel { color: #1f2933; }"
        )
        
        # Title
        title = QLabel("Create your cover letter")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setWeight(QFont.Bold)
        title.setFont(title_font)
        title.setStyleSheet("color: #102a43; margin-bottom: 4px;")
        main_layout.addWidget(title)
        
        # Subtitle
        subtitle = QLabel("Provide the job details and any notes to generate a tailored cover letter.")
        subtitle_font = QFont()
        subtitle_font.setPointSize(11)
        subtitle.setFont(subtitle_font)
        subtitle.setStyleSheet("color: #52606d; margin-bottom: 12px;")
        main_layout.addWidget(subtitle)
        
        # Job Description
        job_label = QLabel("Job Description")
        job_label.setStyleSheet("""
            font-weight: 500;
            font-size: 12px;
            color: #243b53;
            margin-bottom: 8px;
        """)
        main_layout.addWidget(job_label)
        
        self.job_text = QTextEdit()
        self.job_text.setPlaceholderText("Paste the job description here...")
        self.job_text.setMinimumHeight(220)
        self.job_text.setStyleSheet("""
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
        main_layout.addWidget(self.job_text)
        main_layout.addSpacing(16)
        
        # Notes
        notes_label = QLabel("Notes")
        notes_label.setStyleSheet("""
            font-weight: 500;
            font-size: 12px;
            color: #243b53;
            margin-bottom: 8px;
        """)
        main_layout.addWidget(notes_label)
        
        self.notes_text = QTextEdit()
        self.notes_text.setPlaceholderText(
            "Add custom instructions or company/recipient details:\n"
            "Company: Eclipse Foundation\n"
            "Recipient: John Smith\n"
            "\n"
            "Then add your notes: Emphasize Java and Spring, keep it concise, mention I am moving to Belgium, etc."
        )
        self.notes_text.setMinimumHeight(100)
        self.notes_text.setStyleSheet("""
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
        main_layout.addWidget(self.notes_text)
        main_layout.addSpacing(10)

        line_color_label = QLabel("Separator Line Color")
        line_color_label.setStyleSheet(
            "font-weight: 500; font-size: 12px; color: #243b53; margin-bottom: 6px;"
        )
        main_layout.addWidget(line_color_label)

        color_row = QHBoxLayout()
        color_row.setContentsMargins(0, 0, 0, 0)
        color_row.setSpacing(8)


        self.line_color_input = QLineEdit()
        self.line_color_input.setPlaceholderText("e.g. #0F766E or black")
        self.line_color_input.setText("black")
        self.line_color_input.setStyleSheet("""
            QLineEdit {
                border: 1px solid #cbd2d9;
                border-radius: 8px;
                padding: 8px;
                font-size: 12px;
                background-color: #ffffff;
            }
            QLineEdit:focus {
                border: 1px solid #0f6cbd;
                background-color: #ffffff;
            }
        """)
        color_row.addWidget(self.line_color_input)

        # Color picker button
        self.color_picker_btn = QToolButton()
        self.color_picker_btn.setText("Pick")
        self.color_picker_btn.setToolTip("Pick a color from palette")
        self.color_picker_btn.setCursor(Qt.PointingHandCursor)
        self.color_picker_btn.setMinimumHeight(34)
        self.color_picker_btn.setStyleSheet(
            "QToolButton {"
            "background-color: #f0f4f8;"
            "color: #243b53;"
            "border: 1px solid #cbd2d9;"
            "border-radius: 8px;"
            "padding: 0 10px;"
            "font-size: 12px;"
            "font-weight: 500;"
            "}"
            "QToolButton:hover { background-color: #e4ebf2; }"
            "QToolButton:pressed { background-color: #d9e2ec; padding-top: 1px; }"
        )
        self.color_picker_btn.clicked.connect(self.open_color_dialog)
        color_row.addWidget(self.color_picker_btn)

        main_layout.addLayout(color_row)

        color_hint = QLabel("Accepts hex codes or color names. Example: #0F766E, navy")
        color_hint.setStyleSheet("font-size: 11px; color: #7b8794; margin-top: 2px; margin-bottom: 6px;")
        main_layout.addWidget(color_hint)
        
        main_layout.addStretch()
        
        # Generate Button
        self.generate_button = QPushButton(self._default_generate_text)
        self.generate_button.setEnabled(False)
        self.generate_button.clicked.connect(self.on_generate_clicked)
        self.generate_button.setMinimumHeight(44)
        self.generate_button.setCursor(Qt.PointingHandCursor)
        self.generate_button.setStyleSheet("""
            QPushButton {
                background-color: #0f6cbd;
                color: white;
                border: none;
                border-radius: 8px;
                font-weight: 500;
                font-size: 13px;
                padding: 10px;
                margin-top: 16px;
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
        main_layout.addWidget(self.generate_button)

        self.generate_status_label = QLabel("")
        self.generate_status_label.setVisible(False)
        self.generate_status_label.setStyleSheet("font-size: 11px; color: #666666; margin-top: 8px;")
        main_layout.addWidget(self.generate_status_label)
        
        self.setLayout(main_layout)
        
        # Connect text changes to enable/disable generate button
        self.job_text.textChanged.connect(self.on_text_changed)

    def open_color_dialog(self):
        """Open a QColorDialog and set the hex code in the input if selected."""
        initial = self.line_color_input.text().strip()

        from PySide6.QtGui import QColor

        color = QColor(initial) if initial else QColor("black")
        dlg = QColorDialog(self)
        dlg.setCurrentColor(color)
        dlg.setOption(QColorDialog.ShowAlphaChannel, False)
        if dlg.exec():
            picked = dlg.selectedColor()
            if picked.isValid():
                self.line_color_input.setText(picked.name().upper())
    
    def on_text_changed(self):
        """Update Generate button state based on job description."""
        self.generate_button.setEnabled(bool(self.job_text.toPlainText().strip()))
    
    def on_generate_clicked(self):
        """Emit signal with current inputs."""
        job_description = self.job_text.toPlainText()
        notes = self.notes_text.toPlainText()
        self.generate_clicked.emit(job_description, notes)
    
    def clear(self):
        """Clear all input fields."""
        self.job_text.clear()
        self.notes_text.clear()
        self.line_color_input.setText("black")

    def get_line_color_value(self) -> str:
        """Return current separator color input value."""
        return self.line_color_input.text().strip()
    
    def lock(self):
        """Lock input fields during generation."""
        self.job_text.setEnabled(False)
        self.notes_text.setEnabled(False)
        self.line_color_input.setEnabled(False)
        self.generate_button.setEnabled(False)
        self.set_generating_state(True, "Generation in progress...")
    
    def unlock(self):
        """Unlock input fields."""
        self.job_text.setEnabled(True)
        self.notes_text.setEnabled(True)
        self.line_color_input.setEnabled(True)
        self.set_generating_state(False)
        self.on_text_changed()

    def set_generating_state(self, is_generating: bool, message: str = "Generation in progress..."):
        """Show or hide generation hint near the button."""
        if is_generating:
            self._is_generating = True
            self._generating_base_message = message
            self._dot_count = 0
            self._elapsed_timer.restart()
            self._update_generating_ui()
            self._generating_timer.start()
            self.generate_status_label.setVisible(True)
        else:
            self._is_generating = False
            self._generating_timer.stop()
            self.generate_button.setText(self._default_generate_text)
            self.generate_status_label.setVisible(False)

    def _update_generating_ui(self):
        """Animate generating text and show elapsed seconds."""
        if not self._is_generating:
            return

        self._dot_count = (self._dot_count + 1) % 4
        dots = "." * self._dot_count
        self.generate_button.setText(f"Generating{dots}")

        elapsed_seconds = max(0, self._elapsed_timer.elapsed() // 1000)
        self.generate_status_label.setText(f"{self._generating_base_message} ({elapsed_seconds}s)")
