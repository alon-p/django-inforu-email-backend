"""The `INFORU` setting: its keys and their defaults."""

from dataclasses import dataclass, field

from django.conf import settings

from django_inforu_email_backend.exceptions import InforuConfigurationError

DEFAULT_API_URL = "https://capi.inforu.co.il/api/v2/Umail/Message/Send"
DEFAULT_CAMPAIGN_NAME = "Django"
DEFAULT_REQUEST_TIMEOUT_SECONDS = 15


@dataclass(frozen=True)
class InforuSettings:
    """The `INFORU` setting, with the defaults filled in."""

    auth_token: str = field(repr=False)  # a secret: keep it out of error reports
    api_url: str
    campaign_name: str
    timeout: float


def load_settings() -> InforuSettings:
    """Read on every call, not on import, so that overridden settings apply."""
    config = getattr(settings, "INFORU", {})
    auth_token = config.get("AUTH_TOKEN")
    if not auth_token:
        raise InforuConfigurationError("INFORU['AUTH_TOKEN'] is not set.")
    return InforuSettings(
        auth_token=auth_token,
        api_url=config.get("EMAIL_API_URL", DEFAULT_API_URL),
        campaign_name=config.get("EMAIL_CAMPAIGN_NAME", DEFAULT_CAMPAIGN_NAME),
        timeout=config.get("REQUEST_TIMEOUT_SECONDS", DEFAULT_REQUEST_TIMEOUT_SECONDS),
    )
