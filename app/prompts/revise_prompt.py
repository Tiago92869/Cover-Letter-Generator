"""Prompt builders for cover letter revision workflow (future phase)."""


def build_revision_prompt(current_content: str, revision_request: str) -> str:
	"""Build prompt for revising existing cover letter body text."""
	return f"""
Revise the cover letter below according to the user request.

Rules:
- Preserve sections not targeted by the request.
- Keep tone professional, concise, and natural.
- Do not invent unsupported experience.
- Return plain text only.

Current content:
{current_content}

Revision request:
{revision_request}
""".strip()
