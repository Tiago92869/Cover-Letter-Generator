"""
Application state management.
"""

from enum import Enum
from typing import Optional
from dataclasses import dataclass
from app.models.draft import CoverLetterDraft


class AppState(Enum):
    """Main application states."""
    IDLE = "idle"
    GENERATING = "generating"
    REVIEWING = "reviewing"
    REVISING = "revising"
    ERROR = "error"


@dataclass
class ApplicationState:
    """Current application state container."""
    current_state: AppState = AppState.IDLE
    active_draft: Optional[CoverLetterDraft] = None
    error_message: Optional[str] = None
    
    def reset(self) -> None:
        """Reset to idle state with no draft."""
        self.current_state = AppState.IDLE
        self.active_draft = None
        self.error_message = None
