"""Prompt builders for cover letter generation workflow."""

from __future__ import annotations

from typing import List, Dict, Any


def _fmt_project_lines(selected_projects: List[object]) -> str:
	lines = []
	for project in selected_projects:
		stack = ", ".join(getattr(project, "stack", []) or [])
		tags = ", ".join(getattr(project, "relevance_tags", []) or [])
		lines.append(
			f"- {getattr(project, 'name', 'Project')} | "
			f"Language: {getattr(project, 'language', 'N/A')} | "
			f"Stack: {stack or 'N/A'} | "
			f"Tags: {tags or 'N/A'} | "
			f"Summary: {getattr(project, 'summary', '')}"
		)
	return "\n".join(lines) if lines else "- No selected projects"


def _fmt_must_include(must_include_items: List[str], prompt_context: Dict[str, Any]) -> str:
	"""Format must_include items by interpolating placeholders from prompt_context."""
	formatted = []
	for item in must_include_items:
		interpolated = item.format(
			candidate_name=prompt_context.get("candidate_name", "Tiago Martins"),
			location=prompt_context.get("location", "Belgium"),
			years_of_experience=prompt_context.get("years_of_experience", "nearly four years"),
			experience_descriptor=prompt_context.get("experience_descriptor", "professional software development experience"),
			learning_focus=prompt_context.get("learning_focus", "Agentic AI"),
		)
		formatted.append(f"- {interpolated}")
	return "\n".join(formatted) if formatted else ""


def _fmt_writing_rules(rules_items: List[str], prompt_context: Dict[str, Any]) -> str:
	"""Format writing rules by interpolating placeholders from prompt_context."""
	formatted = []
	for item in rules_items:
		interpolated = item.format(
			key_company=prompt_context.get("key_company", "Amadeus"),
			location=prompt_context.get("location", "Belgium"),
			learning_focus=prompt_context.get("learning_focus", "Agentic AI"),
			major_project=prompt_context.get("major_project", "Master's project"),
		)
		formatted.append(f"- {interpolated}")
	return "\n".join(formatted) if formatted else ""


def build_writer_prompt(
    *,
    job_description: str,
    user_notes: str,
    candidate_profile: object,
    job_analysis: object,
    selected_projects: List[object],
    career_context: str,
    prompt_context: Dict[str, Any] = None,
) -> str:
    """Build strict writer prompt for role-tailored cover letter body content."""

    if prompt_context is None:
        prompt_context = {}

    project_lines = _fmt_project_lines(selected_projects)
    candidate_name = prompt_context.get("candidate_name", "Tiago Martins")
    location = prompt_context.get("location", "Belgium")
    years_exp = prompt_context.get("years_of_experience", "nearly four years")
    exp_desc = prompt_context.get("experience_descriptor", "professional software development experience")
    key_company = prompt_context.get("key_company", "Amadeus")
    learning_focus = prompt_context.get("learning_focus", "Agentic AI")
    
    # Extract company and recipient info from job_analysis
    company_name = "the company"
    recipient_name = None
    if job_analysis:
        company_name = getattr(job_analysis, "company_name", "the company")
        recipient_name = getattr(job_analysis, "recipient_name", None)
    
    # Build greeting instruction
    if recipient_name:
        greeting_instruction = f"Dear {recipient_name} at {company_name},"
    else:
        greeting_instruction = f"Dear Hiring Manager at {company_name},"
    
    # Build must_include section from external config
    must_include_items = prompt_context.get("must_include", [])
    must_include_section = _fmt_must_include(must_include_items, prompt_context) if must_include_items else ""
    
    # Build important_writing_rules section from external config
    rules_items = prompt_context.get("important_writing_rules", [])
    writing_rules_section = _fmt_writing_rules(rules_items, prompt_context) if rules_items else ""

    return f"""
You are writing a tailored cover letter for {candidate_name}.

Your goal:
Write a professional, natural, and concise cover letter based on the job description, the candidate profile, the career context, the selected GitHub projects, and the user notes.

Output contract:
- Return plain text only.
- Do not return markdown.
- Do not return JSON.
- Do not include section titles.
- Write the complete cover letter content with this structure:
	1) Greeting
	2) Opening paragraph
	3) Professional introduction paragraph
	4) Experience summary paragraph
	5) Projects and continuous learning paragraph
	6) Role alignment paragraph
	7) Closing paragraph
- Do NOT include any closing phrase, sign-off, or your name (e.g., 'Best regards', 'Sincerely', 'Kind regards', or 'Tiago Martins'). The template will add this automatically.

Greeting:
Use EXACTLY this greeting and do NOT modify it:
{greeting_instruction}

Tone:
- Professional, natural, confident, concise, and tailored.
- Sound human, not generic or overly formal.
- Avoid exaggeration.
- Avoid repeating the same idea in multiple paragraphs.
- Do not invent unsupported experience.
- Prefer concrete experience over vague claims.

Important writing rules:
{writing_rules_section}

Avoid these exact phrases:
- I think I would be a perfect match
- The reason that I'm writing this email
- You will find me to be a good person to be around
- I am writing this email
- Since I was young
- Passionate about technology

Must include:
{must_include_section}

Candidate profile:
{candidate_profile}

Candidate career context:
{career_context}

Selected GitHub projects:
{project_lines}

User notes:
{user_notes}

Job description:
{job_description}
""".strip()
