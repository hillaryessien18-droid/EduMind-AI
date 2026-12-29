from django.conf import settings
from django.core.checks import Warning, register


@register()
def email_delivery_check(app_configs, **kwargs):
    """Without SMTP settings, confirmation emails are only printed to the server log, never delivered."""
    if settings.DEBUG or settings.EMAIL_HOST:
        return []
    return [Warning(
        "EMAIL_HOST is not set, so confirmation and receipt emails are not delivered to anyone.",
        hint="Set EMAIL_HOST, EMAIL_PORT, EMAIL_HOST_USER, EMAIL_HOST_PASSWORD and DEFAULT_FROM_EMAIL "
             "(e.g. Brevo or Gmail with an app password).",
        id="accounts.W001",
    )]
