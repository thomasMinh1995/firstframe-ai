from collections.abc import Mapping
from pathlib import Path

from app.core.domains import DomainPlugin


class PromptNotFoundError(FileNotFoundError):
    """Raised when a domain prompt cannot be found."""


class PromptLoader:
    """Loads and caches prompt files for the active creative domain."""

    def __init__(
        self,
        domains_root: Path | None = None,
        *,
        variant: str | None = None,
        overrides: Mapping[str, str] | None = None,
    ) -> None:
        self._domains_root = domains_root or Path(__file__).resolve().parents[3] / "domains"
        self._variant = variant
        self._overrides = dict(overrides or {})
        self._cache: dict[tuple[str, str], str] = {}

    @property
    def variant(self) -> str:
        return self._variant or "default"

    def writing_prompt(self, name: str, domain: DomainPlugin, language: str) -> str:
        from app.application.bilingual_story import writing_instructions
        from app.application.generated_language import bilingual_ai_enabled

        if not bilingual_ai_enabled():
            return self.load(name, domain)
        if (name in {"story_mentor", "story_planner"} and name not in self._overrides
                and self.variant == "ollama-qwen2.5-3b" and language == "English"):
            name += "_en"
        return writing_instructions(language, self.load(name, domain))

    def load(self, logical_name: str, domain: DomainPlugin) -> str:
        if logical_name in self._overrides:
            return self._overrides[logical_name]
        domain_id = domain.metadata.domain_id
        cache_key = (domain_id, logical_name)
        if cache_key in self._cache:
            return self._cache[cache_key]

        prompt_path = self._prompt_path(logical_name, domain)
        if not prompt_path.exists():
            raise PromptNotFoundError(
                f"Prompt '{logical_name}' not found for domain '{domain_id}' at {prompt_path}."
            )

        prompt = prompt_path.read_text(encoding="utf-8").strip()
        if domain_id == "short-film" and logical_name in {
            "story_planner", "story_planner_en", "script_critic", "script_critic_vi"
        }:
            from app.application.scene_craft import extend_prompt

            prompt = extend_prompt(prompt, prompt_path, self._domains_root / domain_id)
        self._cache[cache_key] = prompt
        return prompt

    def _prompt_path(self, logical_name: str, domain: DomainPlugin) -> Path:
        directory = self._domains_root / domain.metadata.domain_id / "prompts"
        if self._variant:
            directory /= self._variant
        return directory / f"{logical_name}_prompt.md"
