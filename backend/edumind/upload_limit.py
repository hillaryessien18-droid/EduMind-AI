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


async def _reject(send):
    body = json.dumps({"detail": f"File too large (max {settings.LESSON_RESOURCE_MAX_MB} MB)."}).encode()
    await send({"type": "http.response.start", "status": 413,
                "headers": [(b"content-type", b"application/json"), (b"content-length", str(len(body)).encode())]})
    await send({"type": "http.response.body", "body": body})


class LessonUploadLimitMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope.get("method") != "POST" or not scope.get("path", "").startswith(UPLOAD_PATH):
            return await self.app(scope, receive, send)
        limit = upload_limit_bytes()
        declared = dict(scope.get("headers") or []).get(b"content-length", b"")
        if declared.isdigit() and int(declared) > limit:
            return await _reject(send)

        received, exceeded, started = 0, False, False

        async def limited_receive():
            nonlocal received, exceeded
            if exceeded:
                return {"type": "http.disconnect"}
            message = await receive()
            if message["type"] == "http.request":
                received += len(message.get("body", b""))
                if received > limit:
                    exceeded = True
                    return {"type": "http.disconnect"}  # Django stops reading and aborts the request
            return message

        async def tracking_send(message):
            nonlocal started
            if message["type"] == "http.response.start":
                started = True
            await send(message)

        await self.app(scope, limited_receive, tracking_send)
        if exceeded and not started:
            await _reject(send)
