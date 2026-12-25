"""Uploaded media (avatars, course photos, payment proofs) on Cloudinary, used when
CLOUDINARY_URL is set. Render's disk is wiped on every deploy, so files can't live there.

A stored name is the delivery path Cloudinary returns, e.g. "image/upload/v1732/edumind/avatars/ada-x1y2.jpg",
so building a URL needs no API call. Images are served with automatic format and quality.
"""
import os
import re
import secrets
import time

import cloudinary
import cloudinary.uploader
import cloudinary.utils
from django.conf import settings
from django.core.files.storage import FileSystemStorage, Storage
from django.utils.deconstruct import deconstructible
from django.utils.text import slugify

FOLDER = "edumind"
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
VERSION = re.compile(r"^v\d+/")


def is_cloudinary_name(name: str) -> bool:
    return name.split("/", 1)[0] in ("image", "raw", "video") and "/upload/" in name


@deconstructible
class CloudinaryMediaStorage(Storage):
    def _save(self, name, content):
        directory, filename = os.path.split(name)
        stem, ext = os.path.splitext(filename)
        ext = ext.lower()
        is_image = ext in IMAGE_EXTENSIONS
        # Raw files keep their extension in the public id; images get it back as the format.
        # Short slug: the stored path must fit FileField's default max_length of 100.
        public_id = f"{FOLDER}/{directory}/{slugify(stem)[:24] or 'file'}-{secrets.token_hex(4)}".replace("//", "/")
        if not is_image:
            public_id += ext
        content.seek(0)
        result = cloudinary.uploader.upload(
            content, public_id=public_id, resource_type="image" if is_image else "raw", overwrite=False,
        )
        return result["secure_url"].split(f"/{cloudinary.config().cloud_name}/", 1)[1]

    def url(self, name):
        if not name:
            return ""
        if name.startswith("image/upload/"):
            name = name.replace("image/upload/", "image/upload/f_auto,q_auto/", 1)
        return f"https://res.cloudinary.com/{cloudinary.config().cloud_name}/{name}"

    def delete(self, name):
        if not is_cloudinary_name(name):
            return
        resource_type, _, rest = name.split("/", 2)
        public_id = VERSION.sub("", rest)
        if resource_type == "image":
            public_id = os.path.splitext(public_id)[0]
        cloudinary.uploader.destroy(public_id, resource_type=resource_type, invalidate=True)

    def exists(self, name):
        return False  # Every upload gets a unique public id.

    def get_available_name(self, name, max_length=None):
        return name  # Uniqueness comes from the random suffix added in _save.


# --- Private files (lesson resources) -------------------------------------------------
# Session files are for enrolled students only, so they never get a public URL.
# On Cloudinary they are uploaded as type "private" and fetched through short-lived signed
# download links; locally they live outside MEDIA_ROOT, so the dev media route can't serve them.

PRIVATE_PREFIX = "private:"


@deconstructible
class CloudinaryPrivateStorage(Storage):
    """Stored name: "private:<public_id>" (raw resource, extension kept in the public id)."""

    def _save(self, name, content):
        directory, filename = os.path.split(name)
        stem, ext = os.path.splitext(filename)
        # The random part is a folder, so the last path segment (which Cloudinary uses as the
        # download's file name) stays readable: ".../3f9c2a7b1d4e6f80/week-1-slides.pdf".
        safe = slugify(stem.replace("_", " "))[:60] or "file"
        public_id = f"{FOLDER}/{directory}/{secrets.token_hex(8)}/{safe}{ext.lower()}".replace("//", "/")
        content.seek(0)
        cloudinary.uploader.upload(content, public_id=public_id, resource_type="raw", type="private", overwrite=False)
        return f"{PRIVATE_PREFIX}{public_id}"

    def signed_download_url(self, name, *, expires_in: int) -> str:
        public_id = name.removeprefix(PRIVATE_PREFIX)
        return cloudinary.utils.private_download_url(
            public_id, "", resource_type="raw", type="private",
            expires_at=int(time.time()) + expires_in, attachment=True,
        )

    def url(self, name):
        return ""  # never public

    def delete(self, name):
        if name and name.startswith(PRIVATE_PREFIX):
            cloudinary.uploader.destroy(name.removeprefix(PRIVATE_PREFIX), resource_type="raw", type="private", invalidate=True)

    def exists(self, name):
        return False

    def get_available_name(self, name, max_length=None):
        return name


@deconstructible
class PrivateFileSystemStorage(FileSystemStorage):
    """Local private files under PRIVATE_MEDIA_ROOT; streamed only by the API after an access check."""

    # Read the setting on each use (the field's storage is built once at import time).
    @property
    def base_location(self):
        return self._value_or_setting(self._location, settings.PRIVATE_MEDIA_ROOT)

    @property
    def location(self):
        return os.path.abspath(self.base_location)

    def url(self, name):
        return ""  # never public

    def get_available_name(self, name, max_length=None):
        directory, filename = os.path.split(name)
        stem, ext = os.path.splitext(filename)
        safe = slugify(stem.replace("_", " "))[:40] or "file"
        return super().get_available_name(os.path.join(directory, f"{safe}-{secrets.token_hex(8)}{ext.lower()}"), max_length)


def private_resource_storage():
    """Storage for new lesson resources: Cloudinary (private) in production, local disk otherwise and in tests."""
    if settings.CLOUDINARY_URL and not settings.TESTING:
        return CloudinaryPrivateStorage()
    return PrivateFileSystemStorage()


def storage_for_name(name: str):
    """The storage that holds an existing file, judged by its stored name, so files uploaded
    before CLOUDINARY_URL was set keep working (until upload_media_to_cloudinary moves them)."""
    return CloudinaryPrivateStorage() if name.startswith(PRIVATE_PREFIX) else PrivateFileSystemStorage()
