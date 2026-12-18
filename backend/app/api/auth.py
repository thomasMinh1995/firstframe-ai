"""Verify identity and project access before any private API handler runs."""

import logging
import os
from dataclasses import asdict, dataclass
from threading import Lock

import firebase_admin
from app.runtime import load_dotenv
from fastapi import APIRouter, HTTPException, Request
from firebase_admin import auth as firebase_auth
from firebase_admin.exceptions import FirebaseError
from google.auth.exceptions import GoogleAuthError
from requests.exceptions import RequestException
from starlette.concurrency import run_in_threadpool
from starlette.datastructures import Headers
from starlette.responses import JSONResponse

from app.api.error_codes import error_payload
from starlette.types import ASGIApp, Receive, Scope, Send

load_dotenv()
logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/auth", tags=["authentication"])
_app_lock = Lock()


@dataclass(frozen=True)
class User:
    uid: str
    email: str
    name: str
    is_admin: bool = False


def firebase_app(project_id: str):
    name = f"firstframe-{project_id}"
    with _app_lock:
        try:
            return firebase_admin.get_app(name)
        except ValueError:
            return firebase_admin.initialize_app(options={"projectId": project_id, "httpTimeout": 10}, name=name)


def verify_google_token(token: str) -> User:
    project_id = os.getenv("FIREBASE_PROJECT_ID", "").strip()
    if not project_id or os.getenv("FIREBASE_AUTH_EMULATOR_HOST"):
        raise HTTPException(503, "Google Login cần Firebase thật được cấu hình ở backend.")
    try:
        app = firebase_app(project_id)
        claims = firebase_auth.verify_id_token(token, app=app, check_revoked=True)
    except (firebase_auth.InvalidIdTokenError, firebase_auth.UserDisabledError) as error:
        raise HTTPException(401, "Phiên đăng nhập không hợp lệ hoặc đã hết hạn.") from error
    except (FirebaseError, GoogleAuthError, RequestException, OSError, ValueError) as error:
        logger.warning("Google authentication unavailable: %s", type(error).__name__)
        raise HTTPException(503, "Chưa xác thực được Google Login. Hãy thử lại sau.") from error
    uid, email = claims.get("uid"), claims.get("email")
    firebase = claims.get("firebase")
    if (not isinstance(uid, str) or not uid.strip() or not isinstance(email, str) or not email.strip()
            or claims.get("email_verified") is not True or not isinstance(firebase, dict)
            or firebase.get("sign_in_provider") != "google.com"):
        raise HTTPException(401, "Hãy đăng nhập bằng tài khoản Google đã xác minh.")
    admins = {value.strip() for value in os.getenv("ADMIN_UIDS", "").split(",") if value.strip()}
    return User(uid, email, str(claims.get("name") or email), uid in admins)


def allowed_origins() -> list[str]:
    return [origin.strip() for origin in os.getenv("CORS_ORIGINS", "").split(",") if origin.strip()] or [
        "http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:3001", "http://127.0.0.1:3001",
    ]


class AuthenticationMiddleware:
    def __init__(self, app: ASGIApp):
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        path = scope.get("path", "")
        root = scope.get("root_path", "")
        if root and path.startswith(root + "/"):
            path = path[len(root):]
        if scope["type"] != "http" or not path.startswith("/api/"):
            await self.app(scope, receive, send)
            return
        try:
            headers = Headers(scope=scope)
            mode = os.getenv("AUTH_MODE", "google").strip()
            if mode == "local":
                peer = (scope.get("client") or ("", 0))[0]
                if (peer not in {"127.0.0.1", "::1", "testclient"}
                        or "forwarded" in headers or "x-forwarded-for" in headers
                        or ("origin" in headers and headers["origin"] not in allowed_origins())):
                    raise HTTPException(403, "Chế độ local chỉ dùng trực tiếp trên máy phát triển.")
                user, owner_uid = User("local", "local@localhost", "Local", True), None
            elif mode == "google":
                scheme, _, token = headers.get("authorization", "").partition(" ")
                if scheme.lower() != "bearer" or not token.strip():
                    raise HTTPException(401, "Hãy đăng nhập Google để sử dụng FirstFrame.")
                user = await run_in_threadpool(verify_google_token, token.strip())
                owner_uid = user.uid
            else:
                raise HTTPException(503, "Cấu hình đăng nhập không hợp lệ.")

            _, _, area, *subpath = path.split("/", 4)
            if area in {"datasets", "demo"} and not user.is_admin:
                raise HTTPException(403, "Chức năng này chỉ dành cho quản trị viên.")
            if area == "projects" and subpath and subpath[0] and owner_uid is not None:
                from app.api.routes.projects import get_project_store

                if not await run_in_threadpool(get_project_store().is_owned_by, subpath[0], owner_uid):
                    raise HTTPException(404, "Không tìm thấy dự án.")
            scope.setdefault("state", {}).update(user=user, owner_uid=owner_uid)
        except HTTPException as error:
            error_headers = {"WWW-Authenticate": "Bearer"} if error.status_code == 401 else None
            await JSONResponse(error_payload(error), status_code=error.status_code, headers=error_headers)(
                scope, receive, send,
            )
            return
        await self.app(scope, receive, send)


@router.get("/me")
def current_user(request: Request):
    return asdict(request.state.user)
