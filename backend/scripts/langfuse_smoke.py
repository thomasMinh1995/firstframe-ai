"""Send one synthetic Story Plan trace from the staging image, or check an existing ID."""

import argparse
import re
import time

from pydantic import BaseModel

from app.application import workflow_tracing as tracing
from app.application.ai_provider import MalformedProviderResponseError
from app.runtime import profile, release

MARKERS = ("token-QA-339", "qa339@example.invalid", "PRIVATE-QA-339")


class Fixture(BaseModel):
    content: str = " ".join(MARKERS)
    critic_status: str = "failed"


@tracing.trace_plan_request
def synthetic_plan(project_id, request):
    tracing.trace_step("planning", output={"raw_output": request.content})
    tracing.trace_saved_plan(request, checkpoint=True)
    error = MalformedProviderResponseError(request.content, raw_output=request.content)
    tracing.trace_step("plan_critic_failed", error=error)
    return request


def verified(rows, trace_id, sha):
    names = {o.name for o in rows}
    if not {"story_plan", "planning", "plan_checkpoint_saved", "plan_critic_failed"} <= names:
        return False
    for row in rows:
        if row.trace_id != trace_id or row.environment != "staging" or row.release != sha:
            return False
        if any(marker in row.model_dump_json() for marker in MARKERS):
            raise ValueError("Unexpected marker")
    return True


def check(project, existing=None):
    if profile() != "staging" or (existing and not re.fullmatch("[a-f0-9]{32}", existing)):
        raise SystemExit("Expected staging and an optional trace ID.")
    trace = tracing.prepare_plan_trace()
    client = trace.client
    if not client:
        raise SystemExit("Trace unavailable. Check SDK, configuration and release.")
    try:
        if [p.name for p in client.api.projects.get().data] != [project]:
            raise SystemExit("Wrong Langfuse project. No trace sent.")
        if not existing:
            synthetic_plan("qa-339", Fixture(), _trace=trace)
            client.flush()
        trace_id = existing or trace.id
        print(f"trace_id={trace_id}", flush=True)
        for attempt in range(10):
            if attempt:
                time.sleep(3)
            rows = client.api.observations.get_many(
                trace_id=trace_id, fields="core,basic,io,metadata,trace_context", limit=10,
            ).data
            if verified(rows, trace_id, release()):
                print(f"Verified staging {release()} observations={len(rows)} markers=0")
                return
        raise SystemExit("Missing or mismatched trace. Check this ID before sending again.")
    finally:
        client.shutdown()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True)
    parser.add_argument("--trace-id")
    args = parser.parse_args()
    try:
        check(args.project, args.trace_id)
    except Exception as exc:  # noqa: BLE001
        raise SystemExit(f"Trace verification failed ({type(exc).__name__}).") from None
