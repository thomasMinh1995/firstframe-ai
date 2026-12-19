"""Audit the actual local Ollama request. No changes to the application provider."""

import hashlib
import json
from pathlib import Path

import httpx

MODELS = {
    "qwen2.5:3b": "357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b",
    "qwen2.5:7b": "845dbda0ea48ed749caafd9e6037047aa19acfcfd82e704d7ca97d631a0b697e",
}
LOCAL = "http://127.0.0.1:11434"


def fingerprint(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def runner_files(*paths):
    return {Path(p).name: hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in paths}


def preflight(report):
    model = report["profile_model"]
    report["measurement_error"] = "ollama_preflight"
    with httpx.Client(base_url=LOCAL, trust_env=False) as local:
        report["provider_version"] = local.get("/api/version").raise_for_status().json()["version"]
        models = local.get("/api/tags").raise_for_status().json()["models"]
    matches = [item for item in models if item["name"] == model]
    if len(matches) != 1:
        raise ValueError("Expected exactly one matching local model")
    report.update(
        digest=matches[0]["digest"], quantization=matches[0]["details"]["quantization_level"]
    )
    if report["digest"] != MODELS[model] or report["quantization"] != "Q4_K_M":
        raise ValueError("Unexpected local model build")
    report.pop("measurement_error")


class AuditedHTTP:
    """Proxy only the synchronous benchmark provider, leaving TestClient alone."""

    def __init__(self, report, step):
        self.report = report
        self.step = step

    def __getattr__(self, name):
        return getattr(httpx, name)

    def post(self, url, **kwargs):
        from app.application.ai_provider import ProviderTimeoutError

        report = self.report
        if report["real_calls"] >= report["budget"]:
            report["budget_reached"] = True
            raise ProviderTimeoutError("Journey budget reached")
        body = kwargs["json"]
        if (
            url != LOCAL + "/api/chat"
            or kwargs.get("trust_env") is not False
            or body["model"] != report["profile_model"]
            or report.get("measurement_error")
            or "wire" in self.step
            or not 0 < kwargs["timeout"] <= 180
        ):
            report["measurement_error"] = "unexpected_request"
            raise ValueError("Refusing unexpected provider, configuration or retry")
        wire = {
            "model": body["model"],
            "timeout": kwargs["timeout"],
            "options": body["options"],
            "request_sha256": fingerprint(body),
            "schema_sha256": fingerprint(body["format"]),
            "system_sha256": hashlib.sha256(body["messages"][0]["content"].encode()).hexdigest(),
            "status": None,
        }
        self.step["wire"] = wire
        if wire["schema_sha256"] != self.step["schema_sha256"]:
            report["measurement_error"] = "wrong_schema"
            raise ValueError("Schema changed before dispatch")
        report["real_calls"] += 1
        response = httpx.post(url, **kwargs)
        wire["status"] = response.status_code
        wire["response_sha256"] = hashlib.sha256(response.content).hexdigest()
        if response.is_success:
            try:
                payload = response.json()
            except ValueError:
                return response  # Normal malformed responses belong to the provider.
            if isinstance(payload, dict):
                for name in (
                    "prompt_eval_count",
                    "eval_count",
                    "load_duration",
                    "total_duration",
                    "done_reason",
                ):
                    if name in payload:
                        wire[name] = payload[name]
                wire["response_model"] = payload.get("model")
                if payload.get("model") != report["profile_model"]:
                    report["measurement_error"] = "wrong_response_model"
                    raise ValueError("Response model differs from the frozen selection")
        return response
