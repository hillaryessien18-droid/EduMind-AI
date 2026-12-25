"""ASGI guard in front of Django for lesson-file uploads (edumind.upload_limit)."""
import asyncio

from django.test import SimpleTestCase, override_settings

from edumind.upload_limit import LessonUploadLimitMiddleware


def run(app, scope, chunks):
    sent, seen = [], {"body": 0, "disconnect": False}
    messages = [{"type": "http.request", "body": c, "more_body": i < len(chunks) - 1} for i, c in enumerate(chunks)]

    async def receive():
        return messages.pop(0) if messages else {"type": "http.disconnect"}

    async def send(message):
        sent.append(message)

    async def downstream(scope, receive, send):
        while True:  # like Django: read the whole body, then respond
            m = await receive()
            if m["type"] == "http.disconnect":
                seen["disconnect"] = True
                return
            seen["body"] += len(m.get("body", b""))
            if not m.get("more_body"):
                break
        await send({"type": "http.response.start", "status": 201, "headers": []})
        await send({"type": "http.response.body", "body": b"ok"})

    asyncio.run(LessonUploadLimitMiddleware(app or downstream)(scope, receive, send))
    return sent, seen


def scope(path="/api/lesson-resources/", method="POST", length=None):
    headers = [(b"content-length", str(length).encode())] if length is not None else []
    return {"type": "http", "method": method, "path": path, "headers": headers}


@override_settings(LESSON_RESOURCE_MAX_MB=1)
class UploadLimitMiddlewareTests(SimpleTestCase):
    LIMIT = 1024 * 1024 + 64 * 1024

    def test_refuses_a_declared_oversized_upload_without_reading_it(self):
        sent, seen = run(None, scope(length=self.LIMIT + 1), [b"x" * 10])
        self.assertEqual(sent[0]["status"], 413)
        self.assertEqual(seen["body"], 0)

    def test_stops_reading_a_body_larger_than_declared(self):
        chunk = b"x" * (256 * 1024)
        sent, seen = run(None, scope(length=1000), [chunk] * 8)  # understated: 2 MB sent
        self.assertTrue(seen["disconnect"])
        self.assertLessEqual(seen["body"], self.LIMIT)
        self.assertEqual(sent[0]["status"], 413)

    def test_normal_uploads_and_other_routes_pass_through(self):
        sent, seen = run(None, scope(length=500), [b"x" * 500])
        self.assertEqual(sent[0]["status"], 201)
        sent, _ = run(None, scope(path="/api/courses/", length=self.LIMIT * 5), [b"x"])
        self.assertEqual(sent[0]["status"], 201)
        sent, _ = run(None, scope(method="GET", length=self.LIMIT * 5), [b""])
        self.assertEqual(sent[0]["status"], 201)
