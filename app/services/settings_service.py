"""
Settings and user profile management.
Handles default user data from JSON and API key from OS credential store.
"""

import json
import os
from typing import Optional, Dict, Any
from pathlib import Path


class SettingsService:
    """Manages application settings and default user profile."""
    
    STORAGE_DIR = Path(__file__).parent.parent / "storage"
    PROFILE_FILE = STORAGE_DIR / "default_profile.json"
    PROJECTS_FILE = STORAGE_DIR / "github_projects.json"
    CANDIDATE_BACKGROUND_FILE = STORAGE_DIR / "candidate_background.md"
    PROMPT_CONTEXT_FILE = STORAGE_DIR / "prompt_context.json"
    DEFAULT_CANDIDATE_BACKGROUND = (
        "Candidate has professional backend development experience across startup and enterprise environments, "
        "with strong Java/Spring and microservices exposure, and a focus on continuous learning."
    )
    
    # Default profile structure
    DEFAULT_PROFILE = {
        "name": "",
        "email": "",
        "phone": "",
        "address": "",
        "city_postal_code": "",
    }
    
    @classmethod
    def ensure_storage_dir(cls) -> None:
        """Ensure storage directory exists."""
        cls.STORAGE_DIR.mkdir(parents=True, exist_ok=True)
    
    @classmethod
    def load_profile(cls) -> Dict[str, str]:
        """
        Load default user profile from JSON file.
        If file doesn't exist, create it with defaults.
        """
        cls.ensure_storage_dir()
        
        if cls.PROFILE_FILE.exists():
            try:
                with open(cls.PROFILE_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                # Return defaults if file is corrupted
                return cls.DEFAULT_PROFILE.copy()
        else:
            # Create profile file with defaults
            cls.save_profile(cls.DEFAULT_PROFILE.copy())
            return cls.DEFAULT_PROFILE.copy()
    
    @classmethod
    def save_profile(cls, profile: Dict[str, str]) -> None:
        """Save user profile to JSON file."""
        cls.ensure_storage_dir()
        with open(cls.PROFILE_FILE, "w", encoding="utf-8") as f:
            json.dump(profile, f, indent=2, ensure_ascii=False)
    
    @classmethod
    def get_api_key(cls) -> Optional[str]:
        """
        Retrieve API key from OS credential store (Windows Credential Manager).
        Returns None if not found.
        """
        try:
            import keyring
            api_key = keyring.get_password("CoverLetterGenerator", "openai_api_key")
            return api_key
        except ImportError:
            # keyring not available, fall back to None
            return None
        except Exception:
            return None
    
    @classmethod
    def set_api_key(cls, api_key: str) -> bool:
        """
        Store API key in OS credential store (Windows Credential Manager).
        Returns True if successful, False otherwise.
        """
        try:
            import keyring
            keyring.set_password("CoverLetterGenerator", "openai_api_key", api_key)
            return True
        except ImportError:
            # keyring not available
            return False
        except Exception:
            return False
    
    @classmethod
    def clear_api_key(cls) -> bool:
        """
        Clear API key from OS credential store.
        Returns True if successful, False otherwise.
        """
        try:
            import keyring
            keyring.delete_password("CoverLetterGenerator", "openai_api_key")
            return True
        except ImportError:
            return False
        except Exception:
            return False
    
    @classmethod
    def load_projects(cls) -> list:
        """Load GitHub projects from JSON file."""
        cls.ensure_storage_dir()
        
        if cls.PROJECTS_FILE.exists():
            try:
                with open(cls.PROJECTS_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return []
        else:
            return []
    
    @classmethod
    def save_projects(cls, projects: list) -> None:
        """Save GitHub projects to JSON file."""
        cls.ensure_storage_dir()
        with open(cls.PROJECTS_FILE, "w", encoding="utf-8") as f:
            json.dump(projects, f, indent=2, ensure_ascii=False)

    @classmethod
    def load_candidate_background(cls) -> str:
        """Load optional candidate background markdown as plain text context."""
        cls.ensure_storage_dir()

        if cls.CANDIDATE_BACKGROUND_FILE.exists():
            try:
                with open(cls.CANDIDATE_BACKGROUND_FILE, "r", encoding="utf-8") as f:
                    content = f.read().strip()
                    return content if content else cls.DEFAULT_CANDIDATE_BACKGROUND
            except OSError:
                return cls.DEFAULT_CANDIDATE_BACKGROUND
        return cls.DEFAULT_CANDIDATE_BACKGROUND

    @classmethod
    def load_prompt_context(cls) -> Dict[str, Any]:
        """Load personal/situational context for prompt generation from external config."""
        cls.ensure_storage_dir()

        if cls.PROMPT_CONTEXT_FILE.exists():
            try:
                with open(cls.PROMPT_CONTEXT_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return {}
        return {}
