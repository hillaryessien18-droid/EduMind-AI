"""Move photos and files saved on the local disk to Cloudinary, after setting CLOUDINARY_URL.

Usage: python manage.py upload_media_to_cloudinary [--dry-run]
Safe to re-run: files already on Cloudinary are skipped. Local copies are left in place.
"""
from django.apps import apps
from django.conf import settings
from django.core.files import File
from django.core.files.storage import default_storage
from django.core.management.base import BaseCommand, CommandError
from django.db import models

from edumind.storage import CloudinaryMediaStorage, is_cloudinary_name


class Command(BaseCommand):
    help = "Upload locally stored media files to Cloudinary and point the database at them."

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true", help="List what would be uploaded without uploading.")

    def handle(self, *args, dry_run, **options):
        if not isinstance(default_storage, CloudinaryMediaStorage):
            raise CommandError("Set CLOUDINARY_URL in backend/.env first.")
        moved = missing = 0
        for model in apps.get_models():
            fields = [f for f in model._meta.get_fields() if isinstance(f, models.FileField)]
            for field in fields:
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
                    model.objects.filter(pk=obj.pk).update(**{field.name: new_name})
                    moved += 1
        verb = "Would upload" if dry_run else "Uploaded"
        self.stdout.write(self.style.SUCCESS(f"{verb} {moved if not dry_run else 'the files above'}; {missing} missing."))
