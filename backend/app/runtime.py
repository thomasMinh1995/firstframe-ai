"""Read a deployment profile before any local dotenv discovery."""

import os
import re

import dotenv

from app.application.ai_provider import MissingProviderConfigurationError


def profile() -> str:
    name = os.getenv("FIRSTFRAME_ENV", "local").strip().lower()
    if name not in {"local", "staging", "benchmark"}:
        raise MissingProviderConfigurationError("Invalid FIRSTFRAME_ENV.")
    return name


def load_dotenv() -> None:
    if profile() == "local":
        dotenv.load_dotenv(override=False)


def required(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise MissingProviderConfigurationError(f"{name} is required.")
    return value


def release() -> str:
    sha = required("FIRSTFRAME_RELEASE")
    if not re.fullmatch("[a-f0-9]{40}", sha):
        raise MissingProviderConfigurationError("FIRSTFRAME_RELEASE must be a full Git SHA.")
    return sha


def validate_profile() -> None:
    name = profile()
    if name != "local":
        release()
    if name == "benchmark":
        required("GOLDEN_DATASET_VERSION")
        required("METRIC_VERSION")


STAGES = ("planner", "scene_generation", "outline_cut_review", "writer", "critic")
STAGE_ENV = "FIRSTFRAME_STAGE_MODELS"


class InvalidStageModel(MissingProviderConfigurationError):
    pass


def stage_models() -> dict[str, tuple[str, str]]:
    """Each entry is stage=provider:model. Never treat a broken override as a default."""
    raw = os.getenv(STAGE_ENV, "")
    routes = {}
    for entry in raw.split(",") if raw else ():
        stage, _, spec = entry.partition("=")
        provider, _, model = spec.partition(":")
        if (stage not in STAGES or stage in routes or provider not in ("gemini", "openai", "ollama")
                or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._:/-]{0,159}", model)
                or (provider == "gemini" and not re.fullmatch(r"gemini-[a-zA-Z0-9][a-zA-Z0-9._-]{0,126}", model))
                or (profile() == "staging" and provider != os.getenv("AI_PROVIDER", "").strip().lower())):
            raise InvalidStageModel(f"Invalid or duplicate entry in {STAGE_ENV}.")
        routes[stage] = provider, model
    return routes
