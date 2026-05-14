"""Prompt templates for generation and revision workflows."""

from app.prompts.generate_prompt import build_writer_prompt
from app.prompts.revise_prompt import build_revision_prompt

__all__ = [
	"build_writer_prompt",
	"build_revision_prompt",
]
