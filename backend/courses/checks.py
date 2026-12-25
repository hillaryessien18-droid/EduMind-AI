from django.conf import settings
from django.core.checks import Tags, Warning, register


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


@register(Tags.database)
def unmigrated_private_files_check(app_configs, databases=None, **kwargs):
    """Cloudinary is on, but some session files are still on local disk (run by `check --database`,
    e.g. from build.sh after migrate)."""
    if not databases or not settings.CLOUDINARY_URL:
        return []
    from .models import LessonResource
    from edumind.storage import PRIVATE_PREFIX
    warnings = []
    for alias in databases:
        try:
            local = LessonResource.objects.using(alias).exclude(file="").exclude(file__startswith=PRIVATE_PREFIX).count()
        except Exception:  # noqa: BLE001 - e.g. the table doesn't exist yet
            continue
        if local:
            warnings.append(Warning(
                f"{local} lesson session file(s) in database '{alias}' are still stored on local disk although CLOUDINARY_URL is set.",
                hint="Run `python manage.py upload_media_to_cloudinary` before the local disk is wiped, or those files will be lost.",
                id="courses.W002",
            ))
    return warnings
