"""LangGraph-based workflow for cover letter body content generation."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Protocol, TypedDict

from app.prompts.generate_prompt import build_writer_prompt
from app.services.settings_service import SettingsService

try:
	from langgraph.graph import END, START, StateGraph

	LANGGRAPH_AVAILABLE = True
except Exception:
	LANGGRAPH_AVAILABLE = False
	END = "END"
	START = "START"


class LLMCallable(Protocol):
	"""Protocol for pluggable LLM clients used by writer node."""

	def __call__(self, prompt: str) -> str:
		...


@dataclass
class CandidateProfile:
	"""Structured candidate context used by the writer."""

	name: str
	location: str
	degrees: List[str]
	years_experience: str
	experience_summary: List[str]
	strengths: List[str]
	interests: List[str]
	github_url: str
	linkedin_url: str


@dataclass
class GitHubProject:
	"""Project metadata used for role alignment."""

	name: str
	language: str
	stack: List[str] = field(default_factory=list)
	summary: str = ""
	relevance_tags: List[str] = field(default_factory=list)


@dataclass
class WorkflowInput:
	"""Input contract for generation."""

	job_description: str
	user_notes: str
	candidate_profile: CandidateProfile
	github_projects: List[GitHubProject]
	candidate_background: str = ""
	selected_projects: Optional[List[GitHubProject]] = None


@dataclass
class JobAnalysis:
	"""Role analysis extracted from job description."""

	role_name: str
	company_name: str
	recipient_name: Optional[str] = None
	key_requirements: List[str] = field(default_factory=list)
	role_focus: List[str] = field(default_factory=list)


@dataclass
class WorkflowError:
	"""Structured error payload returned on failures."""

	code: str
	message: str
	details: Dict[str, Any] = field(default_factory=dict)


@dataclass
class WorkflowResult:
	"""Output contract for downstream UI integration."""

	success: bool
	content: str = ""
	error: Optional[WorkflowError] = None
	metadata: Dict[str, Any] = field(default_factory=dict)

	def to_output_contract(self) -> Dict[str, str]:
		"""Return preferred output shape for UI/template layer."""
		if self.success:
			return {"content": self.content}
		return {
			"content": "",
			"error_code": self.error.code if self.error else "UNKNOWN",
			"error_message": self.error.message if self.error else "Unknown error",
		}


class WorkflowState(TypedDict, total=False):
	"""LangGraph state object for generation workflow."""

	input_data: WorkflowInput
	job_analysis: JobAnalysis
	selected_projects: List[GitHubProject]
	writing_brief: str
	content: str
	validation_warnings: List[str]
	error: WorkflowError


DEFAULT_CANDIDATE_PROFILE = CandidateProfile(
	name="Tiago Martins",
	location="Belgium",
	degrees=[
		"Bachelor's degree in Management of Information Systems",
		"Master's degree in Management of Information Systems",
	],
	years_experience="nearly 4 years",
	experience_summary=[
		"worked in a startup",
		"worked in a larger corporate company",
		"worked in remote settings",
		"worked in hybrid settings",
	],
	strengths=[
		"adaptable",
		"proactive",
		"fast learner",
		"comfortable with different technologies and team environments",
	],
	interests=[
		"builds projects outside work",
		"works with multiple languages and technologies",
		"keeps up with modern technologies",
		"currently studying Agentic AI",
	],
	github_url="https://github.com/Tiago92869",
	linkedin_url="https://www.linkedin.com/in/tiago-a-martins/",
)


class LangGraphService:
	"""Builds and runs the cover letter writer workflow."""

	def __init__(self, llm_callable: Optional[LLMCallable] = None):
		self._llm_callable = llm_callable
		self._settings = SettingsService()
		self._prompt_context = self._settings.load_prompt_context()
		self._compiled_graph = self._build_graph() if LANGGRAPH_AVAILABLE else None

	def generate_cover_letter(self, input_data: WorkflowInput) -> WorkflowResult:
		"""Run generation workflow and return validated output."""
		state: WorkflowState = {
			"input_data": input_data,
			"validation_warnings": [],
		}

		if LANGGRAPH_AVAILABLE and self._compiled_graph is not None:
			final_state = self._compiled_graph.invoke(state)
		else:
			final_state = self._run_fallback_pipeline(state)

		if "error" in final_state and final_state["error"] is not None:
			return WorkflowResult(
				success=False,
				error=final_state["error"],
				metadata={"warnings": final_state.get("validation_warnings", [])},
			)

		content = final_state.get("content", "").strip()
		if not content:
			return WorkflowResult(
				success=False,
				error=WorkflowError(
					code="EMPTY_CONTENT",
					message="Workflow completed without valid content.",
				),
			)

		return WorkflowResult(
			success=True,
			content=content,
			metadata={
				"job_analysis": final_state.get("job_analysis"),
				"selected_projects": [p.__dict__ for p in final_state.get("selected_projects", [])],
				"warnings": final_state.get("validation_warnings", []),
			},
		)

	def _build_graph(self):
		"""Compile LangGraph nodes and transitions."""
		builder = StateGraph(WorkflowState)
		builder.add_node("job_analysis", self._job_analysis_node)
		builder.add_node("project_selection", self._project_selection_node)
		builder.add_node("writing_brief", self._writing_brief_node)
		builder.add_node("writer", self._writer_node)
		builder.add_node("validation", self._validation_node)

		builder.add_edge(START, "job_analysis")
		builder.add_edge("job_analysis", "project_selection")
		builder.add_edge("project_selection", "writing_brief")
		builder.add_edge("writing_brief", "writer")
		builder.add_edge("writer", "validation")
		builder.add_edge("validation", END)

		return builder.compile()

	def _run_fallback_pipeline(self, state: WorkflowState) -> WorkflowState:
		"""Sequential fallback when LangGraph package is not available."""
		state = self._job_analysis_node(state)
		if state.get("error"):
			return state
		state = self._project_selection_node(state)
		if state.get("error"):
			return state
		state = self._writing_brief_node(state)
		if state.get("error"):
			return state
		state = self._writer_node(state)
		if state.get("error"):
			return state
		return self._validation_node(state)

	def _job_analysis_node(self, state: WorkflowState) -> WorkflowState:
		"""Extract role, company, requirements, and focus from job description."""
		input_data = state["input_data"]
		job_description = input_data.job_description.strip()
		user_notes = input_data.user_notes.strip()

		if not job_description:
			state["error"] = WorkflowError(
				code="INVALID_INPUT",
				message="job_description must not be empty.",
			)
			return state

		# Try to parse manual company and recipient from user notes
		manual_context = self._parse_manual_context(user_notes)
		
		# Extract role name
		role_match = re.search(
			r"(?i)(java|python|backend|full[- ]?stack|software|data|cloud)?\s*(developer|engineer|specialist|analyst)",
			job_description,
		)
		role_name = role_match.group(0).strip().title() if role_match else "Software Developer"

		# Extract company name (prefer manual notes, then strong patterns in job description)
		if manual_context["company"]:
			company_name = manual_context["company"]
		else:
			# Pattern 1: heading like "About the Eclipse Foundation"
			company_match = re.search(
				r"(?im)^\s*about\s+the\s+([A-Z][A-Za-z0-9&\-\. ]{1,80})\s*$",
				job_description,
			)
			if company_match:
				company_name = f"{company_match.group(1).strip()}"
			else:
				# Pattern 2: sentence form "The X is/are/seeks..."
				company_match = re.search(
					r"(?im)^\s*the\s+([A-Z][A-Za-z0-9&\-\. ]{1,80}?)\s+(?:is|are|seeks|provides?)\b",
					job_description,
				)
				if company_match:
					company_name = company_match.group(1).strip()
				else:
					# Pattern 3: fallback - "at/for <Company>" but stop before prose markers
					company_match = re.search(
						r"(?i)(?:at|for)\s+([A-Z][A-Za-z0-9&\-\. ]{1,80}?)(?=\s+(?:that|which|who|supports|is|are|with|to|and)\b|,|\.|$)",
						job_description,
					)
					company_name = company_match.group(1).strip() if company_match else "the company"

		# Extract recipient name (prefer manual)
		recipient_name = manual_context["recipient"]

		requirement_terms = [
			"Java",
			"Python",
			"Spring Boot",
			"REST",
			"API",
			"SQL",
			"PostgreSQL",
			"Docker",
			"Cloud",
			"AWS",
			"Azure",
			"teamwork",
			"collaboration",
		]
		found_reqs = [t for t in requirement_terms if re.search(rf"(?i)\b{re.escape(t)}\b", job_description)]

		role_focus = self._infer_role_focus(job_description, found_reqs)
		state["job_analysis"] = JobAnalysis(
			role_name=role_name,
			company_name=company_name,
			recipient_name=recipient_name,
			key_requirements=found_reqs,
			role_focus=role_focus,
		)
		return state

	def _project_selection_node(self, state: WorkflowState) -> WorkflowState:
		"""Select 2-4 most relevant GitHub projects for the role."""
		input_data = state["input_data"]

		if input_data.selected_projects:
			state["selected_projects"] = input_data.selected_projects[:4]
			return state

		job_analysis = state.get("job_analysis")
		role_focus = set((job_analysis.role_focus if job_analysis else []) + (job_analysis.key_requirements if job_analysis else []))
		role_focus_lower = {x.lower() for x in role_focus}

		def project_score(project: GitHubProject) -> int:
			tokens = {project.language.lower()} | {s.lower() for s in project.stack} | {t.lower() for t in project.relevance_tags}
			return sum(1 for focus in role_focus_lower if focus in tokens)

		ranked = sorted(input_data.github_projects, key=project_score, reverse=True)
		selected = [p for p in ranked if project_score(p) > 0][:4]

		if not selected:
			selected = ranked[:2]

		state["selected_projects"] = selected
		return state

	def _writing_brief_node(self, state: WorkflowState) -> WorkflowState:
		"""Compose compact brief that constrains writer behavior and structure."""
		input_data = state["input_data"]
		job_analysis = state.get("job_analysis")
		selected_projects = state.get("selected_projects", [])

		state["writing_brief"] = (
			"Write a professional, concise, natural cover letter body using this structure: "
			"Greeting, Opening, Professional Introduction, Experience Summary, Projects and Learning, "
			"Role Alignment, Closing, Sign-off. "
			"Do not invent experience. Mention CV has broader details. Mention GitHub and LinkedIn in closing.\n\n"
			f"Role analysis: {job_analysis}\n"
			f"Candidate profile: {input_data.candidate_profile}\n"
			f"Candidate background: {input_data.candidate_background}\n"
			f"Selected GitHub projects: {selected_projects}\n"
			f"User notes: {input_data.user_notes}\n"
		)
		return state

	def _writer_node(self, state: WorkflowState) -> WorkflowState:
		"""Generate the final letter content from the writing brief."""
		input_data = state["input_data"]
		job_analysis = state.get("job_analysis")
		selected_projects = state.get("selected_projects", [])

		prompt = build_writer_prompt(
			job_description=input_data.job_description,
			user_notes=input_data.user_notes,
			candidate_profile=input_data.candidate_profile,
			job_analysis=job_analysis,
			selected_projects=selected_projects,
			career_context=input_data.candidate_background,
			prompt_context=self._prompt_context,
		)

		if self._llm_callable is None:
			state["content"] = self._deterministic_writer(
				input_data=input_data,
				job_analysis=job_analysis,
				selected_projects=selected_projects,
			)
			state["validation_warnings"] = state.get("validation_warnings", []) + [
				"LLM callable not configured; deterministic fallback content used."
			]
			return state

		try:
			raw = self._llm_callable(prompt)
			content = raw.strip()
			
			# Post-process: fix greeting if manual recipient/company were provided
			if job_analysis and (job_analysis.recipient_name or job_analysis.company_name):
				content = self._fix_greeting(content, job_analysis)
			
			state["content"] = content
			return state
		except Exception as exc:
			state["error"] = WorkflowError(
				code="LLM_GENERATION_FAILED",
				message="Writer node failed to generate content.",
				details={"reason": str(exc)},
			)
			return state

	@staticmethod
	def _fix_greeting(content: str, job_analysis: JobAnalysis) -> str:
		"""Replace the greeting with the correct one if manual company/recipient were provided."""
		if not (job_analysis.recipient_name or job_analysis.company_name):
			return content
		
		# Build the correct greeting
		if job_analysis.recipient_name:
			correct_greeting = f"Dear {job_analysis.recipient_name} at {job_analysis.company_name},"
		else:
			correct_greeting = f"Dear Hiring Manager at {job_analysis.company_name},"

		# Normalize leading wrappers/whitespace (LLMs sometimes prepend blank lines or fences)
		text = content.strip()
		if text.startswith("```"):
			text = re.sub(r"^```[a-zA-Z]*\n?", "", text)
			text = re.sub(r"\n?```$", "", text).strip()

		lines = text.splitlines()
		if not lines:
			return correct_greeting

		# Find first greeting-like line near the top
		greeting_idx = -1
		for i, line in enumerate(lines[:8]):
			if line.strip().lower().startswith("dear "):
				greeting_idx = i
				break

		if greeting_idx == -1:
			# No greeting found; prepend a correct one.
			return f"{correct_greeting}\n\n{text}".strip()

		first_line = lines[greeting_idx].strip()
		malformed = (
			len(first_line) > 100
			or any(
				keyword in first_line.lower()
				for keyword in [
					"supports",
					"community",
					"open source",
					"vendor",
					"transparency",
					"commitment",
					"innovation",
					"industries",
					"cloud",
					"edge",
					"strong focus",
					"large-scale",
					"modern backend",
				]
			)
			or (job_analysis.recipient_name and job_analysis.recipient_name not in first_line)
			or (job_analysis.company_name and job_analysis.company_name not in first_line)
		)

		if malformed:
			lines[greeting_idx] = correct_greeting
			return "\n".join(lines).strip()

		return text

	def _validation_node(self, state: WorkflowState) -> WorkflowState:
		"""Validate structure, non-empty output, and anti-hallucination guardrails."""
		content = state.get("content", "").strip()
		if not content:
			state["error"] = WorkflowError(
				code="INVALID_AI_RESPONSE",
				message="Generated response is empty or missing content.",
			)
			return state

		warnings = state.get("validation_warnings", [])
		required_snippets = [
			"Dear",
			"Belgium",
			"CV",
			"GitHub",
			"LinkedIn",
		]
		for snippet in required_snippets:
			if snippet.lower() not in content.lower():
				warnings.append(f"Missing expected section signal: {snippet}")

		forbidden_phrases = [
			"I think I would be a perfect match",
			"The reason that I'm writing this email",
			"You will find me to be a good person to be around",
		]
		for phrase in forbidden_phrases:
			if phrase.lower() in content.lower():
				warnings.append(f"Contains discouraged phrase: {phrase}")

		state["validation_warnings"] = warnings
		return state

	@staticmethod
	def _parse_manual_context(user_notes: str) -> Dict[str, Optional[str]]:
		"""
		Parse company and recipient names from user notes.
		Looks for patterns like:
		  - "Company: GitHub"
		  - "Recipient: John Smith"
		  - "Recipient Name: Jane Doe"
		  - "Hiring Manager: John Smith"
		Handles various separators and formats.
		"""
		result = {"company": None, "recipient": None}
		
		if not user_notes:
			return result
		
		# Try to extract company name
		# Pattern: Company: value (stops at newline, comma, semicolon, or pipe)
		company_patterns = [
			r"(?i)company\s*:\s*([^\n,;|]+?)(?=\n|,|;|\||$)",
			r"(?i)(?:^|\n)company\s*:\s*(.+?)(?=\n|,|$)",
		]
		for pattern in company_patterns:
			match = re.search(pattern, user_notes)
			if match:
				value = match.group(1).strip()
				# Filter out empty strings and very long extractions
				if value and len(value) < 100:
					result["company"] = value
					break
		
		# Try to extract recipient name
		recipient_patterns = [
			r"(?i)(?:recipient\s+name|hiring\s+manager|recipient)\s*:\s*([^\n,;|]+?)(?=\n|,|;|\||$)",
			r"(?i)(?:^|\n)(?:recipient\s+name|hiring\s+manager|recipient)\s*:\s*(.+?)(?=\n|,|$)",
		]
		for pattern in recipient_patterns:
			match = re.search(pattern, user_notes)
			if match:
				value = match.group(1).strip()
				# Filter out empty strings and very long extractions
				if value and len(value) < 100:
					result["recipient"] = value
					break
		
		return result

	@staticmethod
	def _infer_role_focus(job_description: str, requirements: List[str]) -> List[str]:
		"""Infer broad role focus tags from job description and requirements."""
		text = job_description.lower()
		focus: List[str] = []

		def add(tag: str):
			if tag not in focus:
				focus.append(tag)

		if "java" in text or any(r.lower() == "java" for r in requirements):
			add("java")
		if "python" in text or any(r.lower() == "python" for r in requirements):
			add("python")
		if any(k in text for k in ["backend", "rest", "api", "microservice"]):
			add("backend")
			add("api")
		if any(k in text for k in ["cloud", "aws", "azure", "gcp"]):
			add("cloud")
		if any(k in text for k in ["sql", "postgres", "mysql", "database"]):
			add("database")
		if any(k in text for k in ["team", "collabor", "agile"]):
			add("teamwork")

		if not focus:
			focus = ["software", "backend"]
		return focus

	@staticmethod
	def _deterministic_writer(
		input_data: WorkflowInput,
		job_analysis: Optional[JobAnalysis],
		selected_projects: List[GitHubProject],
	) -> str:
		"""Fallback generator used when no LLM is configured."""
		profile = input_data.candidate_profile
		role_name = job_analysis.role_name if job_analysis else "the role"
		company_name = job_analysis.company_name if job_analysis else "your company"

		project_lines = []
		for project in selected_projects[:3]:
			stack_str = ", ".join(project.stack) if project.stack else project.language
			project_lines.append(f"- {project.name} ({stack_str}): {project.summary}")

		projects_block = "\n".join(project_lines) if project_lines else "- Practical repositories on my GitHub profile"

		return (
			"Dear Hiring Manager,\n\n"
			f"I am writing to express my interest in the {role_name} opportunity at {company_name}. "
			"The role strongly aligns with my hands-on engineering background and my interest in building reliable solutions.\n\n"
			f"My name is {profile.name}, and I am currently based in {profile.location}. "
			f"I hold a {profile.degrees[0]} and a {profile.degrees[1]}, with {profile.years_experience} of software development experience. "
			"My CV provides broader details of my professional journey.\n\n"
			"I have worked in both startup and larger corporate environments, and I am comfortable in remote and hybrid collaboration models. "
			"These experiences strengthened my adaptability, communication style, and ability to deliver in diverse team settings.\n\n"
			"Outside work, I continuously build side projects and explore different languages and technologies. "
			"I stay current with modern practices and I am actively studying Agentic AI. "
			"My GitHub profile reflects this practical work:\n"
			f"{projects_block}\n\n"
			"Based on your requirements, I believe my backend development experience, project-driven mindset, and learning agility can add value to your team.\n\n"
			"Thank you for your time and consideration. Please review my CV for full experience details, "
			f"and feel free to review my GitHub ({profile.github_url}) and LinkedIn ({profile.linkedin_url})."
			# No sign-off or name here; template will add it
		)
