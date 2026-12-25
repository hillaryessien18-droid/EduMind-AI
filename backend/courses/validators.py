import os

from django.conf import settings
from django.core.exceptions import ValidationError

ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp"}


def validate_image_upload(file):
    limit = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if file.size > limit:
        raise ValidationError(f"File too large (max {settings.MAX_UPLOAD_SIZE_MB} MB).")
    content_type = getattr(file, "content_type", None)
    if content_type and content_type not in ALLOWED_IMAGE_TYPES:
        raise ValidationError("Only JPEG, PNG or WebP images are allowed.")


# --- Lesson resources (files students download during a study session) -----------------
# Extension -> MIME type. Executables, web pages and scripts that a browser would run
# (.exe, .html, .svg, .js) are deliberately absent.
RESOURCE_TYPES = {
    ".pdf": "application/pdf",
    ".doc": "application/msword",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ".ppt": "application/vnd.ms-powerpoint",
    ".pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    ".xls": "application/vnd.ms-excel",
    ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    ".odt": "application/vnd.oasis.opendocument.text",
    ".ods": "application/vnd.oasis.opendocument.spreadsheet",
    ".odp": "application/vnd.oasis.opendocument.presentation",
    ".epub": "application/epub+zip",
    ".zip": "application/zip",
    ".rtf": "application/rtf",
    ".txt": "text/plain",
    ".md": "text/markdown",
    ".csv": "text/csv",
    ".json": "application/json",
    ".py": "text/x-python",
    ".ipynb": "application/x-ipynb+json",
    ".sql": "text/plain",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".gif": "image/gif",
    ".mp3": "audio/mpeg",
    ".m4a": "audio/mp4",
}
_ZIP = (b"PK\x03\x04", b"PK\x05\x06")
_OLE = (b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1",)  # legacy .doc/.ppt/.xls
MAGIC = {
    ".pdf": (b"%PDF",), ".docx": _ZIP, ".pptx": _ZIP, ".xlsx": _ZIP, ".odt": _ZIP, ".ods": _ZIP, ".odp": _ZIP,
    ".epub": _ZIP, ".zip": _ZIP, ".doc": _OLE, ".ppt": _OLE, ".xls": _OLE, ".rtf": (b"{\\rtf",),
    ".png": (b"\x89PNG\r\n\x1a\n",), ".jpg": (b"\xff\xd8\xff",), ".jpeg": (b"\xff\xd8\xff",), ".gif": (b"GIF87a", b"GIF89a"),
    ".webp": (b"RIFF",), ".mp3": (b"ID3", b"\xff\xfb", b"\xff\xf3", b"\xff\xf2"), ".m4a": None,
}
TEXT_TYPES = {".txt", ".md", ".csv", ".json", ".py", ".ipynb", ".sql"}


def resource_extension(name: str) -> str:
    return os.path.splitext(name or "")[1].lower()


def validate_resource_upload(file):
    """Allow common study-material formats only, checked by extension AND file contents."""
    limit = settings.LESSON_RESOURCE_MAX_MB * 1024 * 1024
    if file.size > limit:
        raise ValidationError(f"File too large (max {settings.LESSON_RESOURCE_MAX_MB} MB).")
    if file.size == 0:
        raise ValidationError("The file is empty.")
    ext = resource_extension(getattr(file, "name", ""))
    if ext not in RESOURCE_TYPES:
        allowed = ", ".join(sorted(e.lstrip(".").upper() for e in RESOURCE_TYPES))
        raise ValidationError(f"This file type isn't allowed. Upload one of: {allowed}.")
    file.seek(0)
    head = file.read(8192)
    file.seek(0)
    signatures = MAGIC.get(ext)
    if signatures and not head.startswith(signatures):
        raise ValidationError(f"The file's contents don't match its {ext} extension.")
    if ext == ".m4a" and head[4:8] != b"ftyp":
        raise ValidationError("The file's contents don't match its .m4a extension.")
    if ext == ".webp" and head[8:12] != b"WEBP":
        raise ValidationError("The file's contents don't match its .webp extension.")
    if ext in TEXT_TYPES and b"\x00" in head:
        raise ValidationError(f"That doesn't look like a text {ext} file.")
