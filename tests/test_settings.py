"""Tests of the `INFORU` setting."""

from unittest import mock

import pytest
from pytest_django import Settings

from django_inforu_email_backend.backend import InforuEmailBackend
from django_inforu_email_backend.exceptions import InforuConfigurationError
from tests.factories import make_email, posted_data, send


def test_settings_override_the_defaults(post: mock.Mock, settings: Settings) -> None:
    settings.INFORU = {
        "AUTH_TOKEN": "other",
        "EMAIL_API_URL": "https://inforu.test/send",
        "EMAIL_CAMPAIGN_NAME": "My site",
        "REQUEST_TIMEOUT_SECONDS": 3,
    }
    send(make_email())
    assert post.call_args.args == ("https://inforu.test/send",)
    assert post.call_args.kwargs["headers"] == {"Authorization": "Basic other"}
    assert post.call_args.kwargs["timeout"] == 3
    assert posted_data(post)["CampaignName"] == "My site"


@pytest.mark.parametrize("config", [{}, {"AUTH_TOKEN": ""}])
def test_missing_token_is_a_configuration_error(
    settings: Settings, config: dict[str, str]
) -> None:
    settings.INFORU = config
    with pytest.raises(InforuConfigurationError):
        InforuEmailBackend()


def test_missing_setting_is_a_configuration_error(settings: Settings) -> None:
    del settings.INFORU
    with pytest.raises(InforuConfigurationError):
        InforuEmailBackend()
