"""
Data models for the Cover Letter Generator.
"""

from app.models.draft import (
    CoverLetterDraft,
    DraftStyle,
    GenerationInput,
    RevisionInput,
)
from app.models.state import AppState, ApplicationState

__all__ = [
    "CoverLetterDraft",
    "DraftStyle",
    "GenerationInput",
    "RevisionInput",
    "AppState",
    "ApplicationState",
]
