from django.conf import settings
from django.core.checks import Warning, register


@register()
def email_delivery_check(app_configs, **kwargs):
    """Without Brevo or SMTP settings, confirmation emails are only printed to the server log, never delivered."""
    if settings.DEBUG or settings.BREVO_API_KEY or settings.EMAIL_HOST:
        return []
    return [Warning(
        "Neither BREVO_API_KEY nor EMAIL_HOST is set, so confirmation and receipt emails are not delivered.",
        hint="Set BREVO_API_KEY and DEFAULT_FROM_EMAIL (a sender confirmed in Brevo), or the EMAIL_* SMTP settings.",
        id="accounts.W001",
    )]
