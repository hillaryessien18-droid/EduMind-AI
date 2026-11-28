from django.conf import settings
from django.core.exceptions import ValidationError

ALLOWED_PROOF_TYPES = {"image/jpeg", "image/png", "image/webp", "application/pdf"}


def validate_proof_upload(file):
    limit = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if file.size > limit:
        raise ValidationError(f"File too large (max {settings.MAX_UPLOAD_SIZE_MB} MB).")
    content_type = getattr(file, "content_type", None)
    if content_type and content_type not in ALLOWED_PROOF_TYPES:
        raise ValidationError("Upload the receipt as a JPEG, PNG, WebP image or a PDF.")
