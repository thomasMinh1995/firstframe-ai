"""Exercise the production validators with the same recorded text, without network access."""
import os
from unittest.mock import patch

from pydantic import ValidationError

from app.application.ai_provider import MalformedProviderResponseError, StructuredResult
from app.application.review_failure import critic_error_code
from app.application.screenplay_composition import SceneSourceConflict
from scripts import qwen_probes as probes


class Planned(Exception):
    pass


def replay(row, output, v2):
    task, key, version, _, _ = row
    if row not in set(probes.matrix()):
        raise ValueError("Unknown probe")
    if (task == "line" and (version == "B") != v2
            or not v2 and (task, version) in {("plan", "C"), ("review", "B")}):
        return "different_contract"
    if not output.get("done") or output.get("done_reason") == "length":
        return "incomplete"
    provider = probes.OllamaProvider(probes.OllamaProviderConfig(probes.SMALL))
    provider.local_model_digest = lambda: probes.MODELS[probes.SMALL]
    calls = []

    def respond(request):
        if calls:
            raise AssertionError("Unexpected second generation")
        calls.append(request.stage)
        obj = request.response_model.model_validate_json(output["message"]["content"])
        return StructuredResult(output=obj, model=probes.SMALL)

    def stop(plan):
        raise Planned()

    provider.request_structured = respond
    sample = next(s for s in probes.cases() if s["id"] == key)
    with patch.object(probes.workflow.writing_profile, "CANDIDATES", {}), patch.dict(
            os.environ, FIRSTFRAME_BILINGUAL_AI="true", DATASET_RECORDING="off",
                    FIRSTFRAME_QWEN_WRITING_V2=str(v2).lower()), patch.object(
            probes.moment_plan, "choose", return_value=version == "C"):
        service = probes.workflow.create_story_generation_service(provider)
        try:
            if task == "plan":
                service.plan(sample["idea"], (), response_language=sample["target"], on_planned=stop)
            elif task == "clarify":
                service.analyze(sample["idea"], response_language=sample["target"])
            elif task == "review":
                if version == "A":
                    with patch.object(probes.workflow.story_evidence_checks, "collect", return_value=None):
                        probes.critic(key, service)
                else:
                    probes.critic(key, service)
            else:
                probes.write_scene(probes.writer(key, task), provider)
        except Planned:
            pass
        except ValidationError:
            return "invalid_schema"
        except (MalformedProviderResponseError, SceneSourceConflict) as exc:
            return critic_error_code(exc) if task == "review" else type(exc).__name__
        if not calls:
            raise ValueError("No validation")
        return "accepted"
