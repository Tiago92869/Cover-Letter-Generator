"""Settings panel for API key management."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
	QWidget,
	QVBoxLayout,
	QLabel,
	QLineEdit,
	QPushButton,
	QHBoxLayout,
)

from app.services.ai_service import AIService
from app.services.settings_service import SettingsService


class SettingsPanel(QWidget):
	"""Settings panel with secure API key actions."""

	api_key_changed = Signal(bool)

	def __init__(self, settings_service: SettingsService):
		super().__init__()
		self.settings_service = settings_service
		self.init_ui()
		self.refresh_status()

	def init_ui(self):
		"""Build settings UI controls."""
		layout = QVBoxLayout()
		layout.setContentsMargins(28, 20, 28, 24)
		layout.setSpacing(10)

		title = QLabel("Settings")
		title_font = QFont()
		title_font.setPointSize(16)
		title_font.setWeight(QFont.Bold)
		title.setFont(title_font)
		title.setStyleSheet("color: #102a43; margin-bottom: 4px;")
		layout.addWidget(title)

		subtitle = QLabel(
			"Store your OpenAI API key securely in Windows Credential Manager. "
			"It is never saved in plain JSON."
		)
		subtitle.setWordWrap(True)
		subtitle.setStyleSheet("color: #52606d; font-size: 11px; margin-bottom: 12px;")
		layout.addWidget(subtitle)

		key_label = QLabel("OpenAI API Key")
		key_label.setStyleSheet("font-weight: 500; font-size: 12px; color: #243b53;")
		layout.addWidget(key_label)

		self.key_input = QLineEdit()
		self.key_input.setPlaceholderText("sk-...")
		self.key_input.setEchoMode(QLineEdit.Password)
		self.key_input.setStyleSheet(
			"QLineEdit { border: 1px solid #cbd2d9; border-radius: 8px; padding: 10px; font-size: 12px; background-color: #ffffff; }"
			"QLineEdit:focus { border: 1px solid #0f6cbd; }"
		)
		layout.addWidget(self.key_input)

		self.status_label = QLabel("")
		self.status_label.setWordWrap(True)
		self.status_label.setStyleSheet("font-size: 11px; color: #52606d;")
		layout.addWidget(self.status_label)

		button_row = QHBoxLayout()
		button_row.setSpacing(8)

		self.save_button = QPushButton("Save Key")
		self.save_button.clicked.connect(self.on_save_key)
		self.save_button.setCursor(Qt.PointingHandCursor)

		self.test_button = QPushButton("Test Connection")
		self.test_button.clicked.connect(self.on_test_key)
		self.test_button.setCursor(Qt.PointingHandCursor)

		self.remove_button = QPushButton("Remove Key")
		self.remove_button.clicked.connect(self.on_remove_key)
		self.remove_button.setCursor(Qt.PointingHandCursor)

		for button in (self.save_button, self.test_button, self.remove_button):
			button.setMinimumHeight(36)

		self.save_button.setStyleSheet(
			"QPushButton { background-color: #0f6cbd; color: white; border: none; border-radius: 8px; padding: 8px 12px; font-weight: 500; }"
			"QPushButton:hover { background-color: #115ea3; }"
			"QPushButton:pressed { background-color: #0c3b6b; padding-top: 9px; padding-bottom: 7px; }"
		)
		self.test_button.setStyleSheet(
			"QPushButton { background-color: #f0f4f8; color: #334e68; border: 1px solid #cbd2d9; border-radius: 8px; padding: 8px 12px; }"
			"QPushButton:hover { background-color: #e4ebf2; }"
			"QPushButton:pressed { background-color: #d9e2ec; padding-top: 9px; padding-bottom: 7px; }"
		)
		self.remove_button.setStyleSheet(
			"QPushButton { background-color: #fff5f5; color: #9b1c1c; border: 1px solid #f5c2c7; border-radius: 8px; padding: 8px 12px; }"
			"QPushButton:hover { background-color: #ffe3e3; }"
			"QPushButton:pressed { background-color: #ffdada; padding-top: 9px; padding-bottom: 7px; }"
		)

		button_row.addWidget(self.save_button)
		button_row.addWidget(self.test_button)
		button_row.addWidget(self.remove_button)
		layout.addLayout(button_row)

		layout.addStretch()
		self.setLayout(layout)

	def refresh_status(self):
		"""Refresh status label from stored key availability."""
		stored = self.settings_service.get_api_key()
		if stored:
			masked = f"...{stored[-4:]}" if len(stored) >= 4 else "(masked)"
			self.status_label.setText(f"Stored key detected ({masked}).")
			self.status_label.setStyleSheet("font-size: 11px; color: #0f5132;")
		else:
			self.status_label.setText("No key stored. Add one to enable AI generation.")
			self.status_label.setStyleSheet("font-size: 11px; color: #666666;")

	def on_save_key(self):
		"""Save key to Windows Credential Manager."""
		key = self.key_input.text().strip()
		if not key:
			self.status_label.setText("Please enter an API key before saving.")
			self.status_label.setStyleSheet("font-size: 11px; color: #9b1c1c;")
			return

		ok = self.settings_service.set_api_key(key)
		if ok:
			self.key_input.clear()
			self.refresh_status()
			self.api_key_changed.emit(True)
		else:
			self.status_label.setText("Failed to save key to credential store.")
			self.status_label.setStyleSheet("font-size: 11px; color: #9b1c1c;")

	def on_test_key(self):
		"""Test API key validity via OpenAI endpoint."""
		key = self.key_input.text().strip() or (self.settings_service.get_api_key() or "")
		ok, message = AIService.validate_api_key(key)
		if ok:
			self.status_label.setText(message)
			self.status_label.setStyleSheet("font-size: 11px; color: #0f5132;")
		else:
			self.status_label.setText(message)
			self.status_label.setStyleSheet("font-size: 11px; color: #9b1c1c;")

	def on_remove_key(self):
		"""Remove key from Windows Credential Manager."""
		ok = self.settings_service.clear_api_key()
		if ok:
			self.key_input.clear()
			self.refresh_status()
			self.api_key_changed.emit(False)
		else:
			self.status_label.setText("Failed to remove key from credential store.")
			self.status_label.setStyleSheet("font-size: 11px; color: #9b1c1c;")
