"""
Main application window redesigned to match mockups.
Tabbed interface with clean, minimal design.
"""

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QTabBar, QStackedWidget,
    QMessageBox, QLabel, QFrame, QSizePolicy, QFileDialog, QComboBox, QPushButton,
    QScrollArea, QGraphicsOpacityEffect
)
from PySide6.QtCore import Qt, QCoreApplication, QPropertyAnimation, QEasingCurve
from datetime import datetime
import re

from app.models.state import AppState, ApplicationState
from app.models.draft import CoverLetterDraft, DraftStyle
from app.services.ai_service import AIService, OpenAILLMCallable
from app.services.pdf_service import PDFService
from app.services.settings_service import SettingsService
from app.services.template_service import TemplateService
from app.ui.preview_panel import PreviewPanel
from app.ui.input_panel import InputPanel
from app.ui.revision_panel import RevisionPanel
from app.ui.settings_dialog import SettingsPanel
from app.ui.projects_panel import ProjectsPanel


class MainWindow(QMainWindow):
    """Main application window with tabbed interface matching mockups."""

    @staticmethod
    def _extract_company_name_from_notes(notes: str) -> str:
        """Extract company name from notes when explicitly provided."""
        if not notes:
            return ""

        match = re.search(r"(?im)^\s*company\s*[:=-]\s*([^\n,;|]+)\s*$", notes)
        if match:
            return match.group(1).strip(" .,:;-")
        return ""

    @staticmethod
    def _extract_company_name(job_description: str) -> str:
        """Try to extract a company name from common job-description patterns."""
        if not job_description:
            return ""

        patterns = [
            # Heading form: "About the Eclipse Foundation"
            r"(?im)^\s*about\s+the\s+([A-Z][A-Za-z0-9&'\-. ]{1,80})\s*$",
            # Sentence form: "The Eclipse Foundation is/seeks/provides..."
            r"(?im)^\s*the\s+([A-Z][A-Za-z0-9&'\-. ]{1,80}?)\s+(?:is|are|seeks|provides?)\b",
            # Generic form: "join/at/for <Company>" with prose stopper
            r"(?i)(?:join|at|for)\s+([A-Z][A-Za-z0-9&'\-. ]{1,80}?)(?=\s+(?:that|which|who|supports|is|are|with|to|and)\b|,|\.|$)",
            r"(?i)company\s*:\s*([A-Z][A-Za-z0-9&'\-. ]{1,80})",
        ]

        for pattern in patterns:
            match = re.search(pattern, job_description)
            if not match:
                continue

            candidate = re.sub(r"\s+", " ", match.group(1)).strip(" .,:;-")
            if candidate:
                return candidate

        return ""

    @staticmethod
    def _extract_recipient_name(notes: str) -> str:
        """Extract recipient name from notes when explicitly provided."""
        if not notes:
            return ""

        patterns = [
            r"(?i)(?:hiring manager|manager name|recipient|dear)\s*[:=-]\s*([A-Z][A-Za-z'\-]+(?:\s+[A-Z][A-Za-z'\-]+){1,2})",
            r"(?i)(?:hiring manager is|manager is)\s+([A-Z][A-Za-z'\-]+(?:\s+[A-Z][A-Za-z'\-]+){1,2})",
        ]

        for pattern in patterns:
            match = re.search(pattern, notes)
            if match:
                return match.group(1).strip(" .,:;-")

        raw_notes = notes.strip()
        if re.fullmatch(r"[A-Z][A-Za-z'\-]+(?:\s+[A-Z][A-Za-z'\-]+){1,2}", raw_notes):
            return raw_notes

        return ""

    @staticmethod
    def _extract_color_from_notes(notes: str) -> str:
        """Extract a color token (hex or known color name) from notes."""
        if not notes:
            return ""

        hex_match = re.search(r"#(?:[0-9a-fA-F]{6})\b", notes)
        if hex_match:
            return hex_match.group(0)

        color_names = [
            "dark red", "dark blue", "dark green",
            "black", "white", "red", "green", "blue", "yellow", "cyan",
            "magenta", "gray", "grey", "silver", "maroon", "olive", "lime",
            "aqua", "teal", "navy", "purple", "fuchsia", "orange", "pink", "brown",
        ]
        lower_notes = notes.lower()
        for color_name in color_names:
            if re.search(rf"\b{re.escape(color_name)}\b", lower_notes):
                return color_name

        return ""

    def _resolve_accent_color(self, notes: str) -> str:
        """Resolve separator line color from template input first, then notes, then black."""
        color_from_input = self.input_panel.get_line_color_value() if hasattr(self, "input_panel") else ""
        if color_from_input:
            return TemplateService._parse_color(color_from_input)

        color_from_notes = self._extract_color_from_notes(notes)
        if color_from_notes:
            return TemplateService._parse_color(color_from_notes)

        return "#000000"
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AI Cover Letter Generator")
        self.setGeometry(100, 100, 1600, 1000)
        self.setMinimumSize(1400, 800)
        
        # Initialize services
        self.settings = SettingsService()
        self.template_service = TemplateService()
        self.pdf_service = PDFService()
        self.ai_service = AIService()
        self.ai_ready = False
        self.selected_template_name = "conroo_cover_letter.html"
        self.selected_accent_color = "#000000"
        self._panel_fade_animation = None
        
        # Application state
        self.app_state = ApplicationState()
        
        # Load default user profile
        self.user_profile = self.settings.load_profile()

        # Configure AI service from runtime token sources.
        self.refresh_ai_service()
        
        # Initialize UI
        self.init_ui()
        
        # Show initial state
        self.preview_panel.show_placeholder()
    
    def init_ui(self):
        """Initialize the main UI layout with tabs."""
        central_widget = QWidget()
        central_widget.setStyleSheet("background-color: #ffffff;")
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Tab bar at top
        self.tab_bar = QTabBar()
        self.tab_bar.setDrawBase(False)
        self.tab_bar.setShape(QTabBar.Shape.RoundedNorth)
        self.tab_bar.setDocumentMode(True)
        self.tab_bar.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.tab_bar.setFixedHeight(44)
        
        # Add tabs with icons/labels
        self.tab_input = self.tab_bar.addTab("Input")
        self.tab_templates = self.tab_bar.addTab("Templates")
        self.tab_settings = self.tab_bar.addTab("Settings")
        
        # Style tab bar
        tab_style = """
            QTabBar {
                background-color: #f8fbff;
                border-bottom: 1px solid #d9e2ec;
                padding: 0px;
            }
            QTabBar::tab {
                background-color: #f8fbff;
                color: #627d98;
                padding: 12px 16px;
                margin-right: 0px;
                border: none;
                font-size: 13px;
                font-weight: 500;
            }
            QTabBar::tab:selected {
                color: #0f6cbd;
                border-bottom: 3px solid #0f6cbd;
            }
            QTabBar::tab:hover:!selected {
                color: #334e68;
            }
        """
        self.tab_bar.setStyleSheet(tab_style)
        self.tab_bar.currentChanged.connect(self.on_tab_changed)
        
        main_layout.addWidget(self.tab_bar)
        
        # Content area (split-screen)
        content_layout = QHBoxLayout()
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)
        
        # Left side: Preview panel
        self.preview_panel = PreviewPanel()
        self.preview_panel.pdf_requested.connect(self.on_pdf_requested)
        self.preview_panel.setMinimumWidth(500)
        self.preview_panel.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        content_layout.addWidget(self.preview_panel, 2)
        
        # Divider
        divider = QFrame()
        divider.setFrameShape(QFrame.VLine)
        divider.setFrameShadow(QFrame.Sunken)
        divider.setLineWidth(1)
        divider.setStyleSheet("background-color: #e0e0e0;")
        content_layout.addWidget(divider)
        
        # Right side: Stacked content (Input / Templates / Settings / Revision)
        self.right_stack = QStackedWidget()
        self.right_stack.setMinimumWidth(400)
        self.right_stack.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.right_stack.setStyleSheet("background-color: #fdfefe;")
        
        # Input panel
        self.input_panel = InputPanel()
        self.input_panel.generate_clicked.connect(self.on_generate_clicked)
        
        # Revision panel
        self.revision_panel = RevisionPanel()
        self.revision_panel.apply_changes_clicked.connect(self.on_apply_changes_clicked)
        self.revision_panel.start_over_clicked.connect(self.on_start_over_clicked)
        
        # Templates & Projects panel (with scroll area)
        templates_wrapper = QWidget()
        templates_wrapper_layout = QVBoxLayout()
        templates_wrapper_layout.setContentsMargins(0, 0, 0, 0)
        templates_wrapper_layout.setSpacing(0)
        
        templates_scroll = QScrollArea()
        templates_scroll.setWidgetResizable(True)
        templates_scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: #ffffff;
            }
            QScrollBar:vertical {
                border: none;
                background: #f5f5f5;
                width: 8px;
            }
            QScrollBar::handle:vertical {
                background: #d0d0d0;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical:hover {
                background: #999999;
            }
        """)
        
        templates_scroll_content = QWidget()
        templates_scroll_layout = QVBoxLayout()
        templates_scroll_layout.setContentsMargins(28, 20, 28, 24)
        templates_scroll_layout.setSpacing(18)
        
        # Template Selection Section
        templates_title = QLabel("Templates")
        templates_title.setStyleSheet("font-size: 16px; font-weight: 700; color: #102a43;")
        templates_scroll_layout.addWidget(templates_title)

        templates_subtitle = QLabel("Choose which visual template is used for preview and PDF export.")
        templates_subtitle.setWordWrap(True)
        templates_subtitle.setStyleSheet("font-size: 11px; color: #52606d; margin-bottom: 8px;")
        templates_scroll_layout.addWidget(templates_subtitle)


        self.template_combo = QComboBox()
        self.template_combo.addItem("Conroo (Modern Default)", "conroo_cover_letter.html")
        self.template_combo.addItem("Modern Elegant", "modern_elegant_cover_letter.html")
        self.template_combo.addItem("Minimalist Professional", "minimalist_professional_cover_letter.html")
        self.template_combo.addItem("Executive Classic", "executive_classic_cover_letter.html")
        self.template_combo.addItem("Classic (Legacy)", "cover_letter.html")
        self.template_combo.setStyleSheet(
            "QComboBox { border: 1px solid #cbd2d9; border-radius: 8px; padding: 8px; font-size: 12px; background: #ffffff; }"
            "QComboBox:focus { border: 1px solid #0f6cbd; }"
        )
        templates_scroll_layout.addWidget(self.template_combo)

        apply_template_button = QPushButton("Apply Template")
        apply_template_button.setMinimumHeight(36)
        apply_template_button.setStyleSheet(
            "QPushButton { background-color: #0f6cbd; color: white; border: none; border-radius: 8px; padding: 8px 12px; font-weight: 500; }"
            "QPushButton:hover { background-color: #115ea3; }"
            "QPushButton:pressed { background-color: #0c3b6b; padding-top: 9px; padding-bottom: 7px; }"
        )
        apply_template_button.clicked.connect(self.on_apply_template_clicked)
        templates_scroll_layout.addWidget(apply_template_button)

        self.template_status = QLabel("Current template: Conroo")
        self.template_status.setStyleSheet("font-size: 11px; color: #627d98;")
        templates_scroll_layout.addWidget(self.template_status)
        
        templates_scroll_layout.addSpacing(16)
        
        # Projects Panel
        self.projects_panel = ProjectsPanel(self.settings)
        self.projects_panel.projects_changed.connect(self.on_projects_changed)
        templates_scroll_layout.addWidget(self.projects_panel)
        
        templates_scroll_content.setLayout(templates_scroll_layout)
        templates_scroll.setWidget(templates_scroll_content)
        templates_wrapper_layout.addWidget(templates_scroll)
        templates_wrapper.setLayout(templates_wrapper_layout)
        
        templates_panel = templates_wrapper
        
        # Settings panel
        self.settings_panel = SettingsPanel(self.settings)
        self.settings_panel.api_key_changed.connect(self.on_api_key_changed)
        
        self.right_stack.addWidget(self.input_panel)      # Index 0
        self.right_stack.addWidget(templates_panel)       # Index 1
        self.right_stack.addWidget(self.settings_panel)   # Index 2
        self.right_stack.addWidget(self.revision_panel)   # Index 3 (hidden, shown on demand)
        
        self.right_stack.setCurrentIndex(0)
        content_layout.addWidget(self.right_stack, 1)
        
        content_widget = QWidget()
        content_widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        content_widget.setStyleSheet("background-color: #ffffff;")
        content_widget.setLayout(content_layout)
        main_layout.addWidget(content_widget, 1)

        main_layout.setStretch(0, 0)
        main_layout.setStretch(1, 1)
        
        central_widget.setLayout(main_layout)
    
    def on_tab_changed(self, index):
        """Handle tab changes."""
        if index == 0:  # Input tab
            # Show input or revision panel depending on state
            if self.app_state.current_state == AppState.REVIEWING:
                self._set_right_panel(self.revision_panel)
            else:
                self._set_right_panel(self.input_panel)
        elif index == 1:  # Templates tab
            self._set_right_panel(self.right_stack.widget(1))
        elif index == 2:  # Settings tab
            self._set_right_panel(self.right_stack.widget(2))

    def _set_right_panel(self, panel: QWidget):
        """Switch right panel with a subtle fade-in transition."""
        if panel is None:
            return

        self.right_stack.setCurrentWidget(panel)

        effect = QGraphicsOpacityEffect(panel)
        panel.setGraphicsEffect(effect)

        animation = QPropertyAnimation(effect, b"opacity", self)
        animation.setDuration(180)
        animation.setStartValue(0.0)
        animation.setEndValue(1.0)
        animation.setEasingCurve(QEasingCurve.OutCubic)

        # Keep reference to prevent garbage collection during animation
        self._panel_fade_animation = animation

        def _cleanup_effect():
            panel.setGraphicsEffect(None)

        animation.finished.connect(_cleanup_effect)
        animation.start()
    
    def on_generate_clicked(self, job_description: str, notes: str):
        """Handle generate button click."""
        if not job_description.strip():
            QMessageBox.warning(self, "Error", "Job description cannot be empty.")
            return

        if not self.ai_ready:
            self.refresh_ai_service()
        if not self.ai_ready:
            QMessageBox.warning(
                self,
                "Missing API Key",
                "No valid OpenAI API key found. Please add and test your key in the Settings tab.",
            )
            self.tab_bar.setCurrentIndex(2)
            return
        
        # Lock the input
        self.input_panel.lock()
        
        # Update state
        self.app_state.current_state = AppState.GENERATING
        
        # Show loading
        self.preview_panel.show_loading()
        self.input_panel.set_generating_state(True, "Analyzing job description and notes...")
        QCoreApplication.processEvents()
        
        # Generate cover letter body content through workflow service.
        self.simulate_generation(job_description, notes)

    def on_api_key_changed(self, _has_key: bool):
        """Reconfigure AI service whenever key state changes in settings panel."""
        self.refresh_ai_service()

    def on_projects_changed(self):
        """Handle projects list changes."""
        # Projects are already saved in JSON by ProjectsPanel
        # This is just a signal to indicate projects were modified
        pass

    def refresh_ai_service(self):
        """Build AI service from credential store first, env var fallback second."""
        api_key = AIService.resolve_runtime_api_key(self.settings)
        if not api_key:
            self.ai_service = AIService()
            self.ai_ready = False
            return

        try:
            self.ai_service = AIService(llm_callable=OpenAILLMCallable(api_key=api_key))
            self.ai_ready = True
        except Exception:
            self.ai_service = AIService()
            self.ai_ready = False
    
    def simulate_generation(self, job_description: str, notes: str):
        """Generate content through AI workflow and map it into draft fields."""
        current_date = datetime.now()
        formatted_date = f"{current_date.strftime('%B')} {current_date.day}, {current_date.year}"
        extracted_company_name = self._extract_company_name_from_notes(notes) or self._extract_company_name(job_description)
        extracted_recipient_name = self._extract_recipient_name(notes)
        self.selected_accent_color = self._resolve_accent_color(notes)

        # Load user's GitHub projects from storage
        user_projects = self.settings.load_projects()
        candidate_background = self.settings.load_candidate_background()

        result = self.ai_service.generate_cover_letter_content(
            job_description=job_description,
            user_notes=notes,
            candidate_profile=AIService.build_default_candidate_profile(),
            candidate_background=candidate_background,
            github_projects=user_projects,
            selected_projects=None,
        )

        if not result.get("content"):
            error_message = result.get("error_message", "Generation failed.")
            self.show_error(f"AI generation failed: {error_message}")
            self.input_panel.unlock()
            self.app_state.current_state = AppState.IDLE
            return


        generated_content = result["content"].strip()
        content_blocks = [block.strip() for block in generated_content.split("\n\n") if block.strip()]

        # Remove duplicate signoff/signature if present
        # If the last two blocks are signoff and signature, remove them from paragraphs and use as closing/signature
        if len(content_blocks) >= 2 and ("sincerely" in content_blocks[-2].lower() or "best regards" in content_blocks[-2].lower()):
            paragraphs = content_blocks[:-2]
            signoff = content_blocks[-2]
            signature = content_blocks[-1]
        else:
            paragraphs = content_blocks[:]
            signoff = "Sincerely,"
            signature = self.user_profile.get("name", "Tiago Martins")

        # Remove salutation if present as first paragraph
        if paragraphs and paragraphs[0].lower().startswith("dear "):
            paragraphs = paragraphs[1:]

        draft = CoverLetterDraft(
            applicant_name=self.user_profile.get("name", "Your Name"),
            applicant_email=self.user_profile.get("email", "your.email@example.com"),
            applicant_phone=self.user_profile.get("phone", "+32 492 68 0070"),
            applicant_location=self.user_profile.get("city_postal_code", "Liege 4000"),
            date=formatted_date,
            recipient_name=extracted_recipient_name or "Hiring Manager",
            company_name=extracted_company_name,
            company_address="",
            paragraphs=paragraphs,
            closing=signoff,
            signature=signature,
        )

        draft.style.accent_color = self.selected_accent_color
        
        # Render the template
        try:
            html_content = self.template_service.render_draft(
                draft,
                template_name=self.selected_template_name,
            )
            self.preview_panel.display_html(html_content)
            
            # Update state
            self.app_state.current_state = AppState.REVIEWING
            self.app_state.active_draft = draft
            self.input_panel.set_generating_state(False)
            
            # Switch to revision panel
            self._set_right_panel(self.revision_panel)
            
        except Exception as e:
            self.show_error(f"Error rendering template: {str(e)}")
            self.input_panel.unlock()
            self.app_state.current_state = AppState.IDLE
    
    def on_apply_changes_clicked(self, revision_prompt: str):
        """Handle apply changes button click."""
        if not self.app_state.active_draft:
            QMessageBox.warning(self, "Error", "No active draft to revise.")
            return
        
        self.revision_panel.lock()
        self.preview_panel.show_loading()
        
        self.app_state.current_state = AppState.REVISING
        
        # Simulate revision (Phase 4 will replace this with real LangGraph)
        self.simulate_revision(revision_prompt)
    
    def simulate_revision(self, revision_prompt: str):
        """Apply revision using AI and re-render the draft."""
        if not self.app_state.active_draft:
            return

        result = self.ai_service.revise_cover_letter_content(
            current_paragraphs=self.app_state.active_draft.paragraphs,
            revision_prompt=revision_prompt,
        )

        if not result.get("content"):
            error_message = result.get("error_message", "Revision failed.")
            self.show_error(f"Revision failed: {error_message}")
            self.revision_panel.unlock()
            self.app_state.current_state = AppState.REVIEWING
            return

        revised_text = result["content"].strip()
        revised_paragraphs = [p.strip() for p in revised_text.split("\n\n") if p.strip()]

        # Remove salutation if LLM accidentally included one
        if revised_paragraphs and revised_paragraphs[0].lower().startswith("dear "):
            revised_paragraphs = revised_paragraphs[1:]

        self.app_state.active_draft.paragraphs = revised_paragraphs

        try:
            html_content = self.template_service.render_draft(
                self.app_state.active_draft,
                template_name=self.selected_template_name,
            )
            self.preview_panel.display_html(html_content)
            
            self.app_state.current_state = AppState.REVIEWING
            self.revision_panel.unlock()
            self.revision_panel.clear()
            
        except Exception as e:
            self.show_error(f"Error rendering revised draft: {str(e)}")
            self.revision_panel.unlock()
            self.app_state.current_state = AppState.REVIEWING
    
    def on_start_over_clicked(self):
        """Handle start over button click."""
        self.app_state.reset()
        self.input_panel.clear()
        self.input_panel.unlock()
        self.revision_panel.clear()
        self.preview_panel.show_placeholder()
        self._set_right_panel(self.input_panel)

    def on_apply_template_clicked(self):
        """Apply selected template and rerender current preview if available."""
        selected_name = self.template_combo.currentData()
        if not selected_name:
            return

        self.selected_template_name = selected_name
        self.selected_accent_color = self._resolve_accent_color(self.input_panel.notes_text.toPlainText())
        self.template_status.setText(f"Current template: {self.template_combo.currentText()}")

        if not self.app_state.active_draft:
            return

        try:
            self.app_state.active_draft.style.accent_color = self.selected_accent_color
            html_content = self.template_service.render_draft(
                self.app_state.active_draft,
                template_name=self.selected_template_name,
            )
            self.preview_panel.display_html(html_content)
        except Exception as exc:
            QMessageBox.critical(self, "Template Error", f"Failed to apply template: {str(exc)}")
    
    def on_pdf_requested(self):
        """Handle PDF download request."""
        if not self.app_state.active_draft:
            QMessageBox.warning(self, "Error", "No draft to export.")
            return

        # Use user's name for the filename: <Name> Cover Letter.pdf
        user_name = self.user_profile.get("name", "Your Name")
        default_name = self.pdf_service.build_filename_with_name(user_name)

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Cover Letter PDF",
            default_name,
            "PDF Files (*.pdf)",
        )
        if not file_path:
            return
        if not file_path.lower().endswith(".pdf"):
            file_path = f"{file_path}.pdf"

        self.preview_panel.pdf_button.setEnabled(False)
        self.preview_panel.pdf_button.setText("Exporting PDF...")

        self.pdf_service.export_webview_to_pdf(
            web_view=self.preview_panel.web_view,
            output_path=file_path,
            on_finished=self._on_pdf_export_finished,
        )

    def _on_pdf_export_finished(self, success: bool, message: str, output_path: str):
        """Handle completion callback from PDF export service."""
        self.preview_panel.pdf_button.setEnabled(True)
        self.preview_panel.pdf_button.setText("⬇️ Download PDF")

        if success:
            QMessageBox.information(self, "PDF Export", f"Saved successfully:\n{output_path}")
        else:
            QMessageBox.critical(self, "PDF Export Failed", message)
    
    def show_error(self, message: str):
        """Show error popup."""
        self.app_state.current_state = AppState.ERROR
        self.app_state.error_message = message
        QMessageBox.critical(self, "Error", message)
