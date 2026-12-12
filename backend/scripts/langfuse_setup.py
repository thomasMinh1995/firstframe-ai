"""Send a single synthetic observation to the dedicated staging project."""

import os
import time


def validate(url, public, secret):
    if url != "https://jp.cloud.langfuse.com":
        raise ValueError("Check LANGFUSE_BASE_URL")
    if not public.strip():
        raise ValueError("Missing LANGFUSE_PUBLIC_KEY")
    if not secret.strip():
        raise ValueError("Missing LANGFUSE_SECRET_KEY")


def matches(observation, trace_id):
    return (
        observation.trace_id == trace_id
        and observation.environment == "staging"
        and {"benchmark", "qa-338"}.issubset(observation.tags or [])
    )


def main():
    url = os.getenv("LANGFUSE_BASE_URL", "")
    public = os.getenv("LANGFUSE_PUBLIC_KEY", "")
    secret = os.getenv("LANGFUSE_SECRET_KEY", "")
    validate(url, public, secret)
    from langfuse import Langfuse, propagate_attributes

    client = Langfuse(
        base_url=url,
        public_key=public,
        secret_key=secret,
        environment="staging",
        timeout=8,
        sample_rate=1,
        tracing_enabled=True,
    )
    try:
        if [p.name for p in client.api.projects.get().data] != ["firstframe-staging"]:
            raise SystemExit("Unexpected project. No trace sent.")
        with (
            client.start_as_current_observation(name="firstframe-qa-338") as span,
            propagate_attributes(tags=["benchmark", "qa-338"]),
        ):
            span.update(input={"fixture": "synthetic"}, output={"ok": True})
            trace_id = span.trace_id
        client.flush()
        print(f"trace_id={trace_id}", flush=True)
        for attempt in range(10):
            if attempt:
                time.sleep(3)
            rows = client.api.observations.get_many(
                trace_id=trace_id,
                fields="core,basic,trace_context",
                limit=2,
            ).data
            if any(matches(row, trace_id) for row in rows):
                print("Verified firstframe-staging / staging / benchmark / qa-338")
                return
        raise SystemExit("Trace not verified. Inspect the ID before running again.")
    finally:
        client.shutdown()


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001 - redact transport details at the CLI boundary.
        raise SystemExit(
            f"Langfuse probe failed ({type(exc).__name__}). Check configuration and access."
        ) from None
