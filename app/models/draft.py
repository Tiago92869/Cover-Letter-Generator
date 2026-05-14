"""
Data model for cover letter drafts.
"""

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class DraftStyle:
    """Styling options for the cover letter."""
    accent_color: Optional[str] = None


@dataclass
class CoverLetterDraft:
    """Represents a generated or revised cover letter draft."""
    
    # Applicant identity (from default profile + AI extraction if needed)
    applicant_name: Optional[str] = None
    applicant_email: Optional[str] = None
    applicant_phone: Optional[str] = None
    applicant_location: Optional[str] = None
    
    # Letter metadata
    date: Optional[str] = None
    recipient_name: Optional[str] = None
    company_name: Optional[str] = None
    company_address: Optional[str] = None
    
    # Letter content
    paragraphs: List[str] = field(default_factory=list)
    closing: str = "Kind regards,"
    signature: Optional[str] = None
    
    # Styling
    style: DraftStyle = field(default_factory=DraftStyle)

    def is_empty(self) -> bool:
        """Check if the draft has no content yet."""
        return not self.paragraphs


@dataclass
class GenerationInput:
    """Input data for cover letter generation."""
    job_description: str
    notes: str


@dataclass
class RevisionInput:
    """Input data for cover letter revision."""
    current_draft: CoverLetterDraft
    revision_prompt: str
