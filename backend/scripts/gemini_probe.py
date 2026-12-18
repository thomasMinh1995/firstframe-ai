"""One synthetic schema probe. Verify project quota and cost before opting in."""

import argparse
import os
import re
import time

import httpx

from app.application.scene_suggestions import OutlineCutReview


def probe(model, post=httpx.post):
    if os.getenv("GEMINI_BACKEND", "developer") != "developer":
        raise ValueError("This probe requires GEMINI_BACKEND=developer.")
    key = os.getenv("GEMINI_API_KEY", "").strip()
    if not key:
        raise ValueError("Missing GEMINI_API_KEY")
    if not re.fullmatch(r"gemini-[a-zA-Z0-9._-]+", model):
        raise ValueError("Invalid Gemini model ID")
    request = {
        "contents": [
            {
                "parts": [
                    {
                        "text": (
                            "Kiểm cảnh 1. Yêu cầu: Dừng khi con đặt bút xuống. "
                            "Dàn cảnh: Con đặt bút xuống. Mẹ mở cửa. "
                            "Nêu lỗi điểm dừng, số cảnh, yêu cầu và trích nguyên văn hành động thừa."
                        )
                    }
                ]
            }
        ],
        "generationConfig": {
            "responseMimeType": "application/json",
            "responseJsonSchema": OutlineCutReview.model_json_schema(),
            "maxOutputTokens": 1024,
        },
    }
    start = time.monotonic()
    response = post(
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        headers={"x-goog-api-key": key},
        json=request,
        timeout=180,
    )
    if response.status_code == 402:
        raise RuntimeError("Gemini HTTP 402. Stop and check project billing and free tier. No retry.")
    if response.status_code != 200:
        raise RuntimeError(f"Gemini HTTP {response.status_code}")
    try:
        data = response.json()
        candidate = data["candidates"][0]
        if candidate.get("finishReason") != "STOP":
            raise ValueError
        raw = "".join(p["text"] for p in candidate["content"]["parts"] if not p.get("thought"))
        review = OutlineCutReview.model_validate_json(raw)
        return {
            "requested": model,
            "model": data.get("modelVersion"),
            "tokens": (data.get("usageMetadata") or {}).get("totalTokenCount"),
            "elapsed_ms": round(1000 * (time.monotonic() - start)),
            "schema_valid": True,
            "scene": review.scene,
            "reported_problem": bool(review.problem.strip()),
        }
    except (IndexError, ValueError, TypeError, KeyError, AttributeError):
        raise RuntimeError("Gemini invalid response or schema") from None


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True)
    parser.add_argument("--confirm-free-quota", action="store_true", required=True)
    args = parser.parse_args()
    try:
        print(probe(args.model))
    except httpx.HTTPError as exc:
        raise SystemExit(f"Gemini transport error ({type(exc).__name__}). No retry.") from None
    except (ValueError, RuntimeError) as exc:
        raise SystemExit(str(exc)) from None
