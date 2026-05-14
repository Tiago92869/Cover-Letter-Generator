"""
Preview panel for displaying the rendered cover letter using Qt WebEngine.
Styled to match mockup design.
"""

from PySide6.QtWidgets import QWidget, QVBoxLayout, QPushButton
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtCore import Qt, Signal, QUrl
from pathlib import Path


class PreviewPanel(QWidget):
    """Displays the rendered cover letter in a WebEngine view."""
    
    pdf_requested = Signal()  # Emitted when Download PDF is clicked
    
    def __init__(self):
        super().__init__()
        self.template_base_url = QUrl.fromLocalFile(
            str((Path(__file__).resolve().parent.parent / "templates").as_posix()) + "/"
        )
        self.init_ui()
    
    def init_ui(self):
        """Initialize the UI components."""
        layout = QVBoxLayout()
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)
        self.setStyleSheet("background-color: #f6f8fb; color: #1a1a1a;")
        
        # Web Engine View for rendering HTML
        self.web_view = QWebEngineView()
        self.web_view.setZoomFactor(1.1)
        self.web_view.setStyleSheet("""
            QWebEngineView {
                border: 1px solid #d9e2ec;
                border-radius: 10px;
                background-color: #ffffff;
            }
        """)
        layout.addWidget(self.web_view)
        
        # Download PDF Button (initially disabled)
        self.pdf_button = QPushButton("Download PDF")
        self.pdf_button.setEnabled(False)
        self.pdf_button.clicked.connect(self.on_pdf_clicked)
        self.pdf_button.setMinimumHeight(44)
        self.pdf_button.setCursor(Qt.PointingHandCursor)
        self.pdf_button.setStyleSheet("""
            QPushButton {
                background-color: #0f6cbd;
                color: white;
                border: none;
                border-radius: 8px;
                font-weight: 500;
                font-size: 13px;
                padding: 10px 14px;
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
        layout.addWidget(self.pdf_button)
        
        self.setLayout(layout)
    
    def display_html(self, html_content: str):
        """
        Display HTML content in the preview.
        
        Args:
            html_content: HTML string to render
        """
        self.web_view.setHtml(html_content, self.template_base_url)
        self.pdf_button.setEnabled(True)
    
    def show_loading(self):
        """Show a loading indicator."""
        loading_html = """
        <html>
        <head>
            <meta name="color-scheme" content="light">
            <style>
                :root { color-scheme: light; }
                body {
                    font-family: 'Segoe UI', Arial, sans-serif;
                    display: flex;
                    justify-content: center;
                    align-items: center;
                    height: 100vh;
                    margin: 0;
                    background: linear-gradient(135deg, #f5f7fa 0%, #f0f2f5 100%);
                }
                .container {
                    text-align: center;
                    animation: fadeIn 0.35s ease-out;
                }
                .spinner {
                    border: 4px solid #e0e0e0;
                    border-top: 4px solid #0f6cbd;
                    border-radius: 50%;
                    width: 40px;
                    height: 40px;
                    animation: spin 1s linear infinite;
                    margin: 0 auto 20px;
                }
                .dot {
                    animation: blink 1.2s infinite;
                }
                .dot:nth-child(2) { animation-delay: 0.15s; }
                .dot:nth-child(3) { animation-delay: 0.30s; }
                @keyframes spin {
                    0% { transform: rotate(0deg); }
                    100% { transform: rotate(360deg); }
                }
                @keyframes fadeIn {
                    from { opacity: 0; transform: translateY(8px); }
                    to { opacity: 1; transform: translateY(0); }
                }
                @keyframes blink {
                    0%, 80%, 100% { opacity: 0.25; }
                    40% { opacity: 1; }
                }
                .text {
                    font-size: 15px;
                    color: #333333;
                    font-weight: 500;
                    margin-bottom: 8px;
                }
                .subtext {
                    font-size: 13px;
                    color: #666666;
                }
            </style>
        </head>
        <body>
            <div class="container">
                <div class="spinner"></div>
                <div class="text">Generating your cover letter<span class="dot">.</span><span class="dot">.</span><span class="dot">.</span></div>
                <div class="subtext">Analyzing job description and notes...</div>
            </div>
        </body>
        </html>
        """
        self.web_view.setHtml(loading_html)
        self.pdf_button.setEnabled(False)
    
    def show_placeholder(self):
        """Show initial placeholder when no draft exists."""
        placeholder_html = """
        <html>
        <head>
            <meta name="color-scheme" content="light">
            <style>
                :root { color-scheme: light; }
                body {
                    font-family: 'Segoe UI', Arial, sans-serif;
                    display: flex;
                    justify-content: center;
                    align-items: center;
                    height: 100vh;
                    margin: 0;
                    background: linear-gradient(135deg, #f5f7fa 0%, #f0f2f5 100%);
                }
                .container {
                    text-align: center;
                    animation: fadeIn 0.4s ease-out;
                }
                .icon {
                    font-size: 64px;
                    margin-bottom: 16px;
                    animation: float 2.2s ease-in-out infinite;
                }
                .text {
                    font-size: 15px;
                    color: #999999;
                    font-weight: 500;
                }
                .subtext {
                    margin-top: 8px;
                    font-size: 12px;
                    color: #7b8794;
                }
                @keyframes fadeIn {
                    from { opacity: 0; transform: translateY(8px); }
                    to { opacity: 1; transform: translateY(0); }
                }
                @keyframes float {
                    0% { transform: translateY(0px); }
                    50% { transform: translateY(-6px); }
                    100% { transform: translateY(0px); }
                }
            </style>
        </head>
        <body>
            <div class="container">
                <div class="icon">📄</div>
                <div class="text">Your cover letter preview will appear here.</div>
                <div class="subtext">Fill the form and click Generate to start.</div>
            </div>
        </body>
        </html>
        """
        self.web_view.setHtml(placeholder_html)
        self.pdf_button.setEnabled(False)
    
    def on_pdf_clicked(self):
        """Emit signal when PDF download is requested."""
        self.pdf_requested.emit()
