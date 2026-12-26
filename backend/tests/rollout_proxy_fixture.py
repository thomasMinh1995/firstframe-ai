"""Loopback-only upstream for the Caddy rollout check. No Google credentials."""
import os

import uvicorn
from assistant_preview_fixture import app
from fastapi import HTTPException

from app.api import auth


def fixture_user(token):
    if token != "fixture-25":
        raise HTTPException(401)
    return auth.User("qa25", "qa25@example.invalid", "QA", False)


if __name__ == "__main__":
    os.environ["AUTH_MODE"] = "google"
    auth.verify_google_token = fixture_user
    uvicorn.run(app, host="127.0.0.1", port=8134, log_level="warning")
