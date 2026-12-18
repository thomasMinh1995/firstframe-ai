"""Reject oversized API bodies before the request parser can buffer them."""

import os

from starlette.datastructures import Headers
from starlette.exceptions import HTTPException
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app.application.dataset_bundle import MAX_BUNDLE_BYTES, MAX_RESOLUTION_BYTES

DEFAULT_API_MAX_REQUEST_BYTES = 8 * 1024 * 1024


def api_max_request_bytes() -> int:
    limit = int(os.getenv("API_MAX_REQUEST_BYTES", str(DEFAULT_API_MAX_REQUEST_BYTES)))
    if limit < 1:
        raise ValueError("API_MAX_REQUEST_BYTES must be a positive integer.")
    return limit


class RequestBodyLimit:
    def __init__(self, app: ASGIApp, *, max_bytes: int) -> None:
        self.app = app
        self.max_bytes = max_bytes

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        path = scope.get("path", "")
        root = scope.get("root_path", "")
        if root and path.startswith(root + "/"):
            path = path[len(root):]
        if scope["type"] != "http" or not path.startswith("/api/"):
            await self.app(scope, receive, send)
            return

        limit = self.max_bytes
        detail = "Nội dung yêu cầu vượt giới hạn kích thước."
        path = path.rstrip("/")
        if path in ("/api/datasets/bundle/preview", "/api/datasets/bundle/compare"):
            limit = MAX_BUNDLE_BYTES
            detail = "Gói vượt giới hạn 25 MiB."
        elif path == "/api/datasets/bundle/import":
            limit = MAX_BUNDLE_BYTES + MAX_RESOLUTION_BYTES
            detail = "Gói vượt giới hạn 25 MiB."

        try:
            announced = int(Headers(scope=scope).get("content-length", "0"))
        except ValueError:
            announced = -1
        if announced < 0:
            await JSONResponse({"detail": "Content-Length không hợp lệ.", "code": "invalid_request"}, status_code=400)(
                scope, receive, send,
            )
            return
        if announced > limit:
            await JSONResponse({"detail": detail, "code": "request_too_large"}, status_code=413)(scope, receive, send)
            return

        total = 0

        async def receive_with_limit() -> Message:
            nonlocal total
            message = await receive()
            if message["type"] == "http.request":
                total += len(message.get("body", b""))
                if total > limit:
                    raise HTTPException(413, detail)
            return message

        await self.app(scope, receive_with_limit, send)
