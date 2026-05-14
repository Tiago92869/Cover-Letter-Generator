"""
Template rendering service using Jinja2 and Qt WebEngine.
"""

from jinja2 import Environment, FileSystemLoader, TemplateNotFound
from pathlib import Path
from typing import Optional
from app.models.draft import CoverLetterDraft


class TemplateService:
    """Renders cover letter templates using Jinja2."""
    
    TEMPLATE_DIR = Path(__file__).parent.parent / "templates"
    
    def __init__(self):
        """Initialize Jinja2 environment."""
        self.env = Environment(
            loader=FileSystemLoader(str(self.TEMPLATE_DIR)),
            autoescape=True,
        )
    
    def render_draft(self, draft: CoverLetterDraft, template_name: str = "conroo_cover_letter.html") -> str:
        """
        Render a cover letter draft to HTML.
        
        Args:
            draft: CoverLetterDraft object with filled content
            
        Returns:
            HTML string ready for display or PDF export
            
        Raises:
            TemplateNotFound: If template file is missing
            Exception: On rendering errors
        """
        try:
            template = self.env.get_template(template_name)
            
            # Prepare context data
            # Try to load extra profile fields for social links
            profile = None
            try:
                from app.services.settings_service import SettingsService
                profile = SettingsService.load_profile()
            except Exception:
                profile = {}

            context = {
                "applicant_name": draft.applicant_name or "",
                "applicant_email": draft.applicant_email or "",
                "applicant_phone": draft.applicant_phone or "",
                "applicant_location": draft.applicant_location or "",
                "date": draft.date or "",
                "recipient_name": draft.recipient_name or "",
                "company_name": draft.company_name or "",
                "company_address": draft.company_address or "",
                "paragraphs": draft.paragraphs or [],
                "closing": draft.closing or "Kind regards,",
                "signature": draft.signature or "",
                "accent_color": self._parse_color(draft.style.accent_color) if draft.style.accent_color else "#000000",
                "github_url": (profile or {}).get("github", ""),
                "linkedin_url": (profile or {}).get("linkedin", ""),
            }
            
            return template.render(**context)
        except TemplateNotFound:
            raise TemplateNotFound(f"{template_name} not found in templates directory")
        except Exception as e:
            raise Exception(f"Error rendering template: {str(e)}")
    
    @staticmethod
    def _parse_color(color_str: Optional[str]) -> str:
        """
        Parse and normalize color input.
        Accepts hex values (#RRGGBB) and common color names.
        Defaults to black (#000000) if invalid.
        
        Args:
            color_str: Color string (hex or name)
            
        Returns:
            Valid hex color code
        """
        if not color_str:
            return "#000000"
        
        color_str = color_str.strip().lower()
        
        # If already hex, validate format
        if color_str.startswith("#"):
            if len(color_str) == 7 and all(c in "0123456789abcdef" for c in color_str[1:]):
                return color_str
            else:
                return "#000000"
        
        # Map common color names to hex
        color_map = {
            "black": "#000000",
            "white": "#FFFFFF",
            "red": "#FF0000",
            "green": "#008000",
            "blue": "#0000FF",
            "yellow": "#FFFF00",
            "cyan": "#00FFFF",
            "magenta": "#FF00FF",
            "gray": "#808080",
            "grey": "#808080",
            "silver": "#C0C0C0",
            "maroon": "#800000",
            "olive": "#808000",
            "lime": "#00FF00",
            "aqua": "#00FFFF",
            "teal": "#008080",
            "navy": "#000080",
            "purple": "#800080",
            "fuchsia": "#FF00FF",
            "dark red": "#8B0000",
            "dark blue": "#00008B",
            "dark green": "#006400",
            "orange": "#FFA500",
            "pink": "#FFC0CB",
            "brown": "#A52A2A",
        }
        
        return color_map.get(color_str, "#000000")
