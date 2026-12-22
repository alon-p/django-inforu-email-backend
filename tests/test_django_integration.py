"""Tests of sending through Django's own API, configured as a project would be."""

from unittest import mock

import django
import pytest
from django.core.mail import send_mail
from pytest_django import Settings

from tests.factories import posted_data

BACKEND = "django_inforu_email_backend.backend.InforuEmailBackend"


@pytest.fixture(autouse=True)
def configured_backend(settings: Settings) -> None:
    """Undoes the in-memory backend that Django puts in place for tests."""
    if django.VERSION >= (6, 1):
        settings.MAILERS = {"default": {"BACKEND": BACKEND}}
    else:
        settings.EMAIL_BACKEND = BACKEND


def test_send_mail_goes_through_inforu(post: mock.Mock) -> None:
    sent_count = send_mail(
        "Subject",
        "Hello",
        None,  # `DEFAULT_FROM_EMAIL`
        ["user@test.test"],
        html_message="<p>Hello</p>",
    )
    assert sent_count == 1
    data = posted_data(post)
    assert data["FromAddress"] == "sender@test.test"
    assert data["Body"] == "<p>Hello</p>"
    assert data["IncludeContacts"] == [{"Email": "user@test.test"}]
