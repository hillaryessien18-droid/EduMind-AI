"""Uploaded media (avatars, course photos, payment proofs) on Cloudinary, used when
CLOUDINARY_URL is set. Render's disk is wiped on every deploy, so files can't live there.

A stored name is the delivery path Cloudinary returns, e.g. "image/upload/v1732/edumind/avatars/ada-x1y2.jpg",
so building a URL needs no API call. Images are served with automatic format and quality.
"""
import os
import re
import secrets

import cloudinary
import cloudinary.uploader
from django.core.files.storage import Storage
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
