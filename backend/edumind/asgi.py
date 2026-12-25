import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "edumind.settings")
django_application = get_asgi_application()

from edumind.upload_limit import LessonUploadLimitMiddleware  # noqa: E402  (needs settings loaded)

application = LessonUploadLimitMiddleware(django_application)
