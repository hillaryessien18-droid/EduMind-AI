from django.conf import settings
from django.core.checks import Warning, register


@register()
def private_storage_check(app_configs, **kwargs):
    """Session files on local disk vanish on hosts whose disk is wiped on deploy (e.g. Render)."""
    if settings.DEBUG or settings.CLOUDINARY_URL:
        return []
    return [Warning(
        "CLOUDINARY_URL is not set, so lesson session files are stored in PRIVATE_MEDIA_ROOT on local disk.",
        hint="On hosts with an ephemeral disk (Render, Railway, Heroku) set CLOUDINARY_URL, or point "
             "PRIVATE_MEDIA_ROOT at a persistent disk, or uploaded session files will be lost on the next deploy.",
        id="courses.W001",
    )]
