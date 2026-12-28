"""Move photos and files saved on the local disk to Cloudinary, after setting CLOUDINARY_URL.

Usage: python manage.py upload_media_to_cloudinary [--dry-run]
Safe to re-run: files already on Cloudinary are skipped. Local copies are left in place.
Lesson session files are uploaded as private Cloudinary assets (never public).
"""
from pathlib import Path

from django.apps import apps
from django.conf import settings
from django.core.files import File
from django.core.files.storage import default_storage
from django.core.management.base import BaseCommand, CommandError
from django.db import models

from courses.models import LessonResource
from edumind.storage import PRIVATE_PREFIX, CloudinaryMediaStorage, CloudinaryPrivateStorage, is_cloudinary_name


class Command(BaseCommand):
    help = "Upload locally stored media files to Cloudinary and point the database at them."

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true", help="List what would be uploaded without uploading.")

    def handle(self, *args, dry_run, **options):
        if not isinstance(default_storage, CloudinaryMediaStorage):
            raise CommandError("Set CLOUDINARY_CLOUD_NAME, CLOUDINARY_API_KEY and CLOUDINARY_API_SECRET in backend/.env first.")
        moved = missing = 0
        moved_private, missing_private = self.move_private_resources(dry_run)
        moved += moved_private
        missing += missing_private
        for model in apps.get_models():
            fields = [f for f in model._meta.get_fields() if isinstance(f, models.FileField)]
            for field in fields:
                if model is LessonResource:
                    continue  # private files: handled by move_private_resources
                rows = model.objects.exclude(**{field.name: ""}).exclude(**{f"{field.name}__isnull": True})
                for obj in rows:
                    name = getattr(obj, field.name).name
                    if is_cloudinary_name(name):
                        continue
                    path = settings.MEDIA_ROOT / name
                    if not path.exists():
                        missing += 1
                        self.stdout.write(self.style.WARNING(f"Missing on disk: {name}"))
                        continue
                    self.stdout.write(f"{model.__name__}.{field.name}: {name}")
                    if dry_run:
                        continue
                    with open(path, "rb") as f:
                        new_name = default_storage.save(name, File(f))
                    if self.repoint(model, obj.pk, field.name, name, new_name, default_storage):
                        moved += 1
        verb = "Would upload" if dry_run else "Uploaded"
        self.stdout.write(self.style.SUCCESS(f"{verb} {moved if not dry_run else 'the files above'}; {missing} missing."))

    def move_private_resources(self, dry_run):
        moved = missing = 0
        storage = CloudinaryPrivateStorage()
        for resource in LessonResource.objects.exclude(file="").exclude(file__startswith=PRIVATE_PREFIX):
            path = Path(settings.PRIVATE_MEDIA_ROOT) / resource.file.name
            if not path.exists():
                missing += 1
                self.stdout.write(self.style.WARNING(f"Missing on disk: {resource.file.name}"))
                continue
            self.stdout.write(f"LessonResource.file (private): {resource.file.name}")
            if dry_run:
                continue
            with open(path, "rb") as f:
                new_name = storage.save(resource.file.name, File(f))
            if self.repoint(LessonResource, resource.pk, "file", resource.file.name, new_name, storage):
                moved += 1
        return moved, missing

    def repoint(self, model, pk, field, old_name, new_name, storage) -> bool:
        """Point the row at the uploaded copy only if it still names the old file; otherwise
        (deleted, changed, or moved by a concurrent run) remove the copy so nothing is orphaned."""
        try:
            updated = model.objects.filter(pk=pk, **{field: old_name}).update(**{field: new_name})
        except Exception:
            # The update may have committed even though we got an error: only remove the copy
            # if no row points at it, and always re-raise the original error.
            try:
                if not model.objects.filter(**{field: new_name}).exists():
                    storage.delete(new_name)
            except Exception:  # noqa: BLE001
                self.stderr.write(f"Could not clean up {new_name} after a failed update; remove it manually.")
            raise
        if not updated:
            try:
                storage.delete(new_name)
            except Exception:  # noqa: BLE001
                self.stderr.write(f"Could not remove unused copy {new_name}; remove it manually.")
            self.stdout.write(self.style.WARNING(f"Skipped {old_name}: it changed while uploading"))
        return bool(updated)
