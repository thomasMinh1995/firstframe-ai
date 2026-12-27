import logging
import os

from app.application.ai_provider import MissingProviderConfigurationError, StructuredProvider
from app.infrastructure.gemini_provider import GeminiProvider
from app.infrastructure.ollama_provider import OllamaProvider
from app.infrastructure.openai_provider import OpenAIProvider
from app.runtime import load_dotenv, profile, release, required, stage_models, validate_profile

logger = logging.getLogger(__name__)


def create_provider(stage: str | None = None) -> StructuredProvider:
    load_dotenv()
    provider = os.getenv("AI_PROVIDER", "auto").strip().lower() or "auto"
    env = profile()
    if env != "local":
        validate_profile()
        logger.info("FirstFrame environment=%s release=%s", env, release())
        if provider == "disabled":
            raise MissingProviderConfigurationError("AI_PROVIDER is disabled.")
        if provider not in {"openai", "ollama", "gemini"} or (env == "staging" and provider == "ollama"):
            raise MissingProviderConfigurationError("Choose an explicit supported AI_PROVIDER.")
        if provider != "gemini":
            required("OLLAMA_MODEL" if provider == "ollama" else "MODEL")
    if provider == "auto":
        provider = "openai" if os.getenv("OPENAI_API_KEY", "").strip() else "ollama"
    if provider not in {"openai", "ollama", "gemini"}:
        raise MissingProviderConfigurationError("Unknown AI_PROVIDER.")
    provider, model = stage_models().get(stage, (provider, None))
    logger.info("Selected AI provider=%s", provider)
    adapter = {"gemini": GeminiProvider, "openai": OpenAIProvider, "ollama": OllamaProvider}[provider]
    return adapter.from_env(model=model) if model else adapter.from_env()


def planner_provider():
    return create_provider("planner")


def outline_reviewer(generator):
    routes = stage_models()
    if not routes.keys() & {"scene_generation", "outline_cut_review"}:
        return None
    reviewer = create_provider("outline_cut_review")
    if reviewer.metadata == generator.metadata:
        return None
    if isinstance(generator, GeminiProvider) and isinstance(reviewer, GeminiProvider):
        reviewer.share_budget(generator)
    return reviewer
