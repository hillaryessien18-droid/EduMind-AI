"""YouTube links for lesson videos. Only the 11-character video id is ever embedded, so a
lesson can't smuggle in an arbitrary iframe URL."""
import re
from urllib.parse import parse_qs, urlparse

from django.core.exceptions import ValidationError

VIDEO_ID = re.compile(r"^[A-Za-z0-9_-]{11}$")
HOSTS = {"youtube.com", "www.youtube.com", "m.youtube.com", "music.youtube.com", "youtube-nocookie.com", "www.youtube-nocookie.com"}


def video_id(url: str) -> str | None:
    """The video id from a watch, share (youtu.be), embed, shorts or live link, or None."""
    url = (url or "").strip()
    if VIDEO_ID.match(url):
        return url
    parsed = urlparse(url if "//" in url else f"https://{url}")
    host = (parsed.hostname or "").lower()
    parts = [p for p in parsed.path.split("/") if p]
    candidate = None
    if host in ("youtu.be", "www.youtu.be"):
        candidate = parts[0] if parts else None
    elif host in HOSTS:
        if parsed.path == "/watch":
            candidate = (parse_qs(parsed.query).get("v") or [None])[0]
        elif len(parts) >= 2 and parts[0] in ("embed", "shorts", "live", "v"):
            candidate = parts[1]
    return candidate if candidate and VIDEO_ID.match(candidate) else None


def watch_url(vid: str) -> str:
    return f"https://www.youtube.com/watch?v={vid}"


def validate_youtube_url(value):
    if value and not video_id(value):
        raise ValidationError("Use a YouTube video link, e.g. https://www.youtube.com/watch?v=...")
