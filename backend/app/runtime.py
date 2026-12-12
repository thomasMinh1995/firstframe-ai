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
