"""ASGI guard for lesson-file uploads.

Under ASGI, Django reads the whole request body before the view runs, so the view's size
checks would come too late. This wrapper refuses an oversized upload from its
Content-Length, and stops reading a body that turns out larger than declared.
(Production runs on gunicorn/WSGI, where Django reads at most Content-Length bytes.)
"""
import json

from django.conf import settings

UPLOAD_PATH = "/api/lesson-resources/"
FORM_ALLOWANCE = 64 * 1024  # multipart boundaries and the small form fields


def upload_limit_bytes() -> int:
    return settings.LESSON_RESOURCE_MAX_MB * 1024 * 1024 + FORM_ALLOWANCE


def _cors_headers(scope):
    """This 413 bypasses Django's CORS middleware, so add the header it would have sent,
    or the browser hides the response and the app shows a connection error instead."""
    origin = dict(scope.get("headers") or []).get(b"origin", b"").decode("latin-1")
    if origin and origin in settings.CORS_ALLOWED_ORIGINS:
        return [(b"access-control-allow-origin", origin.encode("latin-1")), (b"vary", b"origin")]
    return []


async def _reject(send, scope):
    body = json.dumps({"detail": f"File too large (max {settings.LESSON_RESOURCE_MAX_MB} MB)."}).encode()
    await send({"type": "http.response.start", "status": 413,
                "headers": [(b"content-type", b"application/json"), (b"content-length", str(len(body)).encode()),
                            *_cors_headers(scope)]})
    await send({"type": "http.response.body", "body": body})


class _LimitedRequest:
    """Counts body bytes for one request; past the limit it reports a disconnect so Django stops reading."""

    def __init__(self, receive, send, limit):
        # limit: the smaller of the upload limit and the declared Content-Length (when given)
        self._receive, self._send, self._limit = receive, send, limit
        self.received = 0
        self.exceeded = False
        self.response_started = False

    async def receive(self):
        if self.exceeded:
            return {"type": "http.disconnect"}
        message = await self._receive()
        if message["type"] == "http.request":
            self.received += len(message.get("body", b""))
            if self.received > self._limit:
                self.exceeded = True
                return {"type": "http.disconnect"}
        return message

    async def send(self, message):
        if message["type"] == "http.response.start":
            self.response_started = True
        await self._send(message)


def _is_upload(scope) -> bool:
    return scope["type"] == "http" and scope.get("method") == "POST" and scope.get("path", "").startswith(UPLOAD_PATH)


def _declared_length(scope) -> int:
    value = dict(scope.get("headers") or []).get(b"content-length", b"")
    return int(value) if value.isdigit() else 0


class LessonUploadLimitMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if not _is_upload(scope):
            return await self.app(scope, receive, send)
        limit, declared = upload_limit_bytes(), _declared_length(scope)
        if declared > limit:
            return await _reject(send, scope)
        # A body longer than its declared length is cut off there too.
        request = _LimitedRequest(receive, send, min(limit, declared) if declared else limit)
        await self.app(scope, request.receive, request.send)
        if request.exceeded and not request.response_started:
            await _reject(send, scope)
