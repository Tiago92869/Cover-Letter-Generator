"""
Projects panel for managing GitHub projects.
Allows users to add, view, and remove projects.
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QScrollArea, QFrame
)
from PySide6.QtCore import Qt, Signal, QTimer
from PySide6.QtGui import QFont


class ProjectCard(QFrame):
    """Individual project card displayed in the scrollable area."""
    
    remove_clicked = Signal(int)  # Emits project index
    
    def __init__(self, project: dict, index: int):
        super().__init__()
        self.index = index
        self.project = project
        
        self.setFrameShape(QFrame.StyledPanel)
        self.setFrameShadow(QFrame.Raised)
        self.setStyleSheet("""
            QFrame {
                border: 1px solid #d9e2ec;
                border-radius: 10px;
                background-color: #ffffff;
                padding: 12px;
            }
            QFrame:hover {
                background-color: #f8fbff;
                border: 1px solid #bcccdc;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(12, 8, 8, 8)
        layout.setSpacing(6)
        
        # Header row with title and remove button
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(8)
        
        title_label = QLabel(project.get("name", "Unnamed Project"))
        title_font = QFont()
        title_font.setPointSize(11)
        title_font.setWeight(QFont.Bold)
        title_label.setFont(title_font)
        title_label.setStyleSheet("color: #102a43;")
        header_layout.addWidget(title_label, 1)
        
        remove_button = QPushButton("✕")
        remove_button.setFixedSize(24, 24)
        remove_button.setStyleSheet("""
            QPushButton {
                background-color: #fff1f2;
                color: #c81e1e;
                border: 1px solid #fecdd3;
                border-radius: 4px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #ffe4e6;
            }
            QPushButton:pressed {
                background-color: #fecdd3;
                padding-top: 1px;
            }
        """)
        remove_button.clicked.connect(lambda: self.remove_clicked.emit(self.index))
        header_layout.addWidget(remove_button)
        
        layout.addLayout(header_layout)
        
        tech_value = QLabel(project.get("technologies", "N/A"))
        tech_value.setWordWrap(True)
        tech_value.setStyleSheet("font-size: 11px; color: #334e68;")
        layout.addWidget(tech_value)

        desc_value = QLabel(project.get("description", "No description"))
        desc_value.setWordWrap(True)
        desc_value.setStyleSheet("font-size: 11px; color: #334e68;")
        layout.addWidget(desc_value)
        
        self.setLayout(layout)


class ProjectsPanel(QWidget):
    """Panel for managing GitHub projects."""
    
    projects_changed = Signal()  # Emitted when projects list changes
    
    def __init__(self, settings_service):
        super().__init__()
        self.settings = settings_service
        self.projects = self.settings.load_projects()
        self._feedback_timer = QTimer(self)
        self._feedback_timer.setSingleShot(True)
        self._feedback_timer.timeout.connect(self._hide_feedback)
        self.init_ui()
    
    def init_ui(self):
        """Initialize the UI components."""
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(10)
        
        # Title
        title = QLabel("Projects")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setWeight(QFont.Bold)
        title.setFont(title_font)
        title.setStyleSheet("color: #102a43; margin-bottom: 2px;")
        main_layout.addWidget(title)
        
        # Subtitle
        subtitle = QLabel("Add projects to tailor generation. Only project name is required.")
        subtitle.setWordWrap(True)
        subtitle.setStyleSheet("font-size: 11px; color: #627d98; margin-bottom: 8px;")
        main_layout.addWidget(subtitle)

        self.feedback_label = QLabel("")
        self.feedback_label.setVisible(False)
        self.feedback_label.setStyleSheet(
            "font-size: 11px; color: #0f5132; background-color: #e9f8ef; "
            "border: 1px solid #b7ebc6; border-radius: 6px; padding: 6px 8px;"
        )
        main_layout.addWidget(self.feedback_label)

        form_card = QFrame()
        form_card.setStyleSheet(
            "QFrame {"
            "border: 1px solid #d9e2ec;"
            "border-radius: 10px;"
            "background-color: #f8fbff;"
            "}"
        )
        form_layout = QVBoxLayout()
        form_layout.setContentsMargins(14, 14, 14, 14)
        form_layout.setSpacing(8)
        
        # Project Name Input
        name_label = QLabel("Project")
        name_label.setStyleSheet("font-size: 11px; color: #333333; font-weight: 500;")
        form_layout.addWidget(name_label)
        
        self.project_name_input = QLineEdit()
        self.project_name_input.setPlaceholderText("e.g. CoverLetterGenerator")
        self.project_name_input.setStyleSheet("""
            QLineEdit {
                border: 1px solid #cbd2d9;
                border-radius: 8px;
                padding: 8px;
                font-size: 12px;
                background-color: #ffffff;
            }
            QLineEdit:focus {
                border: 1px solid #0f6cbd;
            }
        """)
        form_layout.addWidget(self.project_name_input)
        
        # Technologies Input
        tech_label = QLabel("Tech Stack (optional)")
        tech_label.setStyleSheet("font-size: 11px; color: #333333; font-weight: 500;")
        form_layout.addWidget(tech_label)
        
        self.tech_input = QLineEdit()
        self.tech_input.setPlaceholderText("e.g. Python, PySide6, Jinja2")
        self.tech_input.setStyleSheet("""
            QLineEdit {
                border: 1px solid #cbd2d9;
                border-radius: 8px;
                padding: 8px;
                font-size: 12px;
                background-color: #ffffff;
            }
            QLineEdit:focus {
                border: 1px solid #0f6cbd;
            }
        """)
        form_layout.addWidget(self.tech_input)
        
        # Description Input
        desc_label = QLabel("Project Summary (optional)")
        desc_label.setStyleSheet("font-size: 11px; color: #333333; font-weight: 500;")
        form_layout.addWidget(desc_label)
        
        self.desc_input = QLineEdit()
        self.desc_input.setPlaceholderText("e.g. AI-powered desktop application for generating personalized cover letters")
        self.desc_input.setStyleSheet("""
            QLineEdit {
                border: 1px solid #cbd2d9;
                border-radius: 8px;
                padding: 8px;
                font-size: 12px;
                background-color: #ffffff;
            }
            QLineEdit:focus {
                border: 1px solid #0f6cbd;
            }
        """)
        form_layout.addWidget(self.desc_input)
        
        # Add Project Button
        add_button = QPushButton("Add Project")
        add_button.setMinimumHeight(36)
        add_button.setStyleSheet("""
            QPushButton {
                background-color: #0f6cbd;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 8px 12px;
                font-weight: 500;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #115ea3;
            }
            QPushButton:pressed {
                background-color: #0c3b6b;
                padding-top: 9px;
                padding-bottom: 7px;
            }
        """)
        add_button.clicked.connect(self.on_add_project)
        form_layout.addWidget(add_button)

        form_card.setLayout(form_layout)
        main_layout.addWidget(form_card)
        
        main_layout.addSpacing(16)
        
        # Projects List Label
        list_label = QLabel("Your Projects")
        list_label.setStyleSheet("font-size: 12px; color: #243b53; font-weight: 600;")
        main_layout.addWidget(list_label)
        
        # Scrollable Projects Area
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("""
            QScrollArea {
                border: 1px solid #d9e2ec;
                border-radius: 10px;
                background-color: #ffffff;
            }
            QScrollBar:vertical {
                border: none;
                background: #f5f5f5;
                width: 8px;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical {
                background: #bcccdc;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical:hover {
                background: #9fb3c8;
            }
        """)
        
        self.projects_container = QWidget()
        self.projects_layout = QVBoxLayout()
        self.projects_layout.setContentsMargins(12, 12, 12, 12)
        self.projects_layout.setSpacing(8)
        self.projects_container.setLayout(self.projects_layout)
        
        scroll_area.setWidget(self.projects_container)
        scroll_area.setMinimumHeight(250)
        main_layout.addWidget(scroll_area)
        
        main_layout.addStretch()
        self.setLayout(main_layout)
        
        # Load projects from storage
        self.refresh_projects_display()
    
    def on_add_project(self):
        """Add a new project."""
        name = self.project_name_input.text().strip()
        tech = self.tech_input.text().strip()
        desc = self.desc_input.text().strip()
        
        if not name:
            return  # Don't add empty projects
        
        new_project = {
            "name": name,
            "technologies": tech or "N/A",
            "description": desc or "No description",
        }
        
        self.projects.append(new_project)
        self.settings.save_projects(self.projects)
        
        # Clear inputs
        self.project_name_input.clear()
        self.tech_input.clear()
        self.desc_input.clear()
        
        self.refresh_projects_display()
        self.projects_changed.emit()
        self._show_feedback("Project added.", is_success=True)
    
    def on_remove_project(self, index: int):
        """Remove a project by index."""
        if 0 <= index < len(self.projects):
            self.projects.pop(index)
            self.settings.save_projects(self.projects)
            self.refresh_projects_display()
            self.projects_changed.emit()
            self._show_feedback("Project removed.", is_success=True)
    
    def refresh_projects_display(self):
        """Refresh the projects display from current projects list."""
        # Clear existing cards
        while self.projects_layout.count():
            item = self.projects_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        # Add project cards
        for i, project in enumerate(self.projects):
            card = ProjectCard(project, i)
            card.remove_clicked.connect(self.on_remove_project)
            self.projects_layout.addWidget(card)
        
        # Add stretch if no projects
        if not self.projects:
            empty_label = QLabel("No projects added yet. Add your first project above!")
            empty_label.setStyleSheet("font-size: 12px; color: #7b8794; text-align: center;")
            empty_label.setAlignment(Qt.AlignCenter)
            self.projects_layout.addWidget(empty_label)
        
        self.projects_layout.addStretch()
    
    def get_projects(self) -> list:
        """Return current projects list."""
        return self.projects

    def _show_feedback(self, message: str, is_success: bool = True):
        """Show a transient feedback message after project actions."""
        if is_success:
            self.feedback_label.setStyleSheet(
                "font-size: 11px; color: #0f5132; background-color: #e9f8ef; "
                "border: 1px solid #b7ebc6; border-radius: 6px; padding: 6px 8px;"
            )
        else:
            self.feedback_label.setStyleSheet(
                "font-size: 11px; color: #842029; background-color: #fdecef; "
                "border: 1px solid #f5c2c7; border-radius: 6px; padding: 6px 8px;"
            )

        self.feedback_label.setText(message)
        self.feedback_label.setVisible(True)
        self._feedback_timer.start(1800)

    def _hide_feedback(self):
        """Hide project feedback label when timer expires."""
        self.feedback_label.setVisible(False)
