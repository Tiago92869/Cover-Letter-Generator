"""AI service facade for cover letter generation workflow."""

from __future__ import annotations

import os
from dataclasses import asdict
from typing import Any, Callable, Dict, List, Optional, Tuple

from app.services.langgraph_service import (
    DEFAULT_CANDIDATE_PROFILE,
    CandidateProfile,
    GitHubProject,
    LangGraphService,
    WorkflowInput,
)

try:
    from openai import OpenAI

    OPENAI_AVAILABLE = True
except Exception:
    OPENAI_AVAILABLE = False


class OpenAILLMCallable:
    """Callable adapter that turns OpenAI Chat API into prompt->text function."""

    def __init__(self, api_key: str, model: str = "gpt-4o-mini"):
        if not OPENAI_AVAILABLE:
            raise RuntimeError("openai package is not available in the environment.")
        self._client = OpenAI(api_key=api_key)
        self._model = model

    def __call__(self, prompt: str) -> str:
        response = self._client.chat.completions.create(
            model=self._model,
            temperature=0.4,
            messages=[
                {
                    "role": "system",
                    "content": "You write concise, professional role-tailored cover letters from structured context.",
                },
                {"role": "user", "content": prompt},
            ],
        )
        content = response.choices[0].message.content if response.choices else ""
        return content or ""


class AIService:
    """Facade used by UI layer to generate cover letter textual content."""

    def __init__(self, llm_callable: Optional[Callable[[str], str]] = None):
        self._llm_callable = llm_callable
        self._workflow = LangGraphService(llm_callable=llm_callable)

    @property
    def has_llm(self) -> bool:
        """Whether this service is backed by a real LLM callable."""
        return self._llm_callable is not None

    @staticmethod
    def resolve_runtime_api_key(settings_service: Any) -> Optional[str]:
        """Resolve API key from credential store first, then env override."""
        key_from_store = settings_service.get_api_key() if settings_service else None
        if key_from_store:
            return key_from_store.strip()
        env_key = os.getenv("OPENAI_API_KEY", "").strip()
        return env_key or None

    @staticmethod
    def validate_api_key(api_key: str) -> Tuple[bool, str]:
        """Validate API key with a lightweight OpenAI API call."""
        if not api_key.strip():
            return False, "API key is empty."
        if not OPENAI_AVAILABLE:
            return False, "OpenAI SDK is not available in this environment."

        try:
            client = OpenAI(api_key=api_key)
            client.models.list()
            return True, "Connection successful."
        except Exception as exc:
            return False, f"OpenAI authentication failed: {str(exc)}"

    @staticmethod
    def build_default_candidate_profile() -> Dict[str, Any]:
        """Return default candidate profile in dict shape expected by UI callers."""
        return asdict(DEFAULT_CANDIDATE_PROFILE)

    @staticmethod
    def _to_candidate_profile(candidate_profile: Optional[Dict[str, Any]]) -> CandidateProfile:
        data = candidate_profile or asdict(DEFAULT_CANDIDATE_PROFILE)
        return CandidateProfile(
            name=data.get("name", DEFAULT_CANDIDATE_PROFILE.name),
            location=data.get("location", DEFAULT_CANDIDATE_PROFILE.location),
            degrees=list(data.get("degrees", DEFAULT_CANDIDATE_PROFILE.degrees)),
            years_experience=data.get("years_experience", DEFAULT_CANDIDATE_PROFILE.years_experience),
            experience_summary=list(
                data.get("experience_summary", DEFAULT_CANDIDATE_PROFILE.experience_summary)
            ),
            strengths=list(data.get("strengths", DEFAULT_CANDIDATE_PROFILE.strengths)),
            interests=list(data.get("interests", DEFAULT_CANDIDATE_PROFILE.interests)),
            github_url=data.get("github_url", DEFAULT_CANDIDATE_PROFILE.github_url),
            linkedin_url=data.get("linkedin_url", DEFAULT_CANDIDATE_PROFILE.linkedin_url),
        )

    @staticmethod
    def _to_projects(projects: Optional[List[Dict[str, Any]]]) -> List[GitHubProject]:
        result: List[GitHubProject] = []
        for item in projects or []:
            result.append(
                GitHubProject(
                    name=item.get("name", "Unnamed Project"),
                    language=item.get("language", "N/A"),
                    stack=list(item.get("stack", [])),
                    summary=item.get("summary", ""),
                    relevance_tags=list(item.get("relevance_tags", [])),
                )
            )
        return result

    def generate_cover_letter_content(
        self,
        *,
        job_description: str,
        user_notes: str,
        candidate_profile: Optional[Dict[str, Any]] = None,
        candidate_background: str = "",
        github_projects: Optional[List[Dict[str, Any]]] = None,
        selected_projects: Optional[List[Dict[str, Any]]] = None,
    ) -> Dict[str, Any]:
        """Generate textual body content and return strict output contract.

        Preferred success output:
            {"content": "..."}

        Failure output:
            {
                "content": "",
                "error_code": "...",
                "error_message": "..."
            }
        """
        workflow_input = WorkflowInput(
            job_description=job_description,
            user_notes=user_notes,
            candidate_profile=self._to_candidate_profile(candidate_profile),
            candidate_background=candidate_background,
            github_projects=self._to_projects(github_projects),
            selected_projects=self._to_projects(selected_projects) if selected_projects else None,
        )

        result = self._workflow.generate_cover_letter(workflow_input)
        output = result.to_output_contract()

        if result.metadata.get("warnings"):
            output["warnings"] = result.metadata["warnings"]
        return output

    def revise_cover_letter_content(
        self,
        *,
        current_paragraphs: List[str],
        revision_prompt: str,
    ) -> Dict[str, Any]:
        """Apply a revision instruction to existing cover letter body paragraphs.

        Returns:
            {"content": "revised paragraphs separated by double newlines"}
            {"content": "", "error_message": "..."}  on failure
        """
        if not self._llm_callable:
            return {"content": "", "error_message": "No LLM configured."}

        current_text = "\n\n".join(current_paragraphs)
        prompt = (
            "You are revising an existing cover letter body.\n\n"
            "--- CURRENT LETTER BODY ---\n"
            f"{current_text}\n"
            "--- END ---\n\n"
            f"Revision instruction: {revision_prompt}\n\n"
            "Return ONLY the revised letter body paragraphs. "
            "Do NOT include a salutation (e.g. 'Dear ...'), sign-off, or signature. "
            "Separate paragraphs with a single blank line. "
            "Keep the same number of paragraphs unless the instruction requires otherwise."
        )

        try:
            revised = self._llm_callable(prompt).strip()
            if not revised:
                return {"content": "", "error_message": "LLM returned empty response."}
            return {"content": revised}
        except Exception as exc:
            return {"content": "", "error_message": str(exc)}
