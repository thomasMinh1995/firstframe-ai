"""Admission limit for AI requests from authenticated accounts."""

import os
from math import ceil
from threading import Lock
from time import monotonic

from fastapi import Depends, HTTPException, Request

WINDOW_SECONDS = 60


class AIRequestQuota:
    def __init__(self) -> None:
        self.limit = int(os.getenv("AI_REQUESTS_PER_MINUTE", "12"))
        if self.limit < 1:
            raise ValueError("AI_REQUESTS_PER_MINUTE must be a positive integer.")
        self._lock = Lock()
        self._expires = monotonic() + WINDOW_SECONDS
        self._counts: dict[str, int] = {}

    def retry_after(self, uid: str) -> int | None:
        with self._lock:
            current = monotonic()
            if current >= self._expires:
                self._counts.clear()
                self._expires = current + WINDOW_SECONDS
            count = self._counts.get(uid, 0)
            if count >= self.limit:
                return ceil(self._expires - current)
            self._counts[uid] = count + 1
            return None


def check_ai_usage(request: Request) -> None:
    uid = request.state.owner_uid
    if uid is None:
        return
    delay = request.app.state.ai_request_quota.retry_after(uid)
    if delay is not None:
        raise HTTPException(
            429, "Tài khoản đã đạt hạn mức yêu cầu AI. Hãy thử lại sau.",
            headers={"Retry-After": str(delay)},
        )


AI_REQUEST_DEPENDENCIES = [Depends(check_ai_usage)]
