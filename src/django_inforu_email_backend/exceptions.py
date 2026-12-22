"""The errors this package raises."""

from django.core.exceptions import ImproperlyConfigured


class InforuConfigurationError(ImproperlyConfigured):
    """The `INFORU` setting is missing or incomplete."""


class InforuAPIError(Exception):
    """The request failed, or Inforu refused the email."""


class UnsupportedAttachmentError(TypeError):
    """The attachment is a raw MIME part, which Inforu can't take."""
