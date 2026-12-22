"""Tests of sending: the request, Inforu's answers and `fail_silently`."""

from unittest import mock

import pytest
import requests
from django.core.mail import get_connection

from django_inforu_email_backend.backend import InforuEmailBackend
from django_inforu_email_backend.exceptions import InforuAPIError
from tests.factories import SUCCESS, make_email, make_response, send


def test_email_is_posted_to_inforu(post: mock.Mock) -> None:
    assert send(make_email()) == 1
    post.assert_called_once_with(
        "https://capi.inforu.co.il/api/v2/Umail/Message/Send",
        json={
            "Data": {
                "CampaignName": "Django",
                "FromAddress": "sender@test.test",
                "FromName": "Sender",
                "Subject": "Subject",
                "Body": "Hello",
                "IncludeContacts": [{"Email": "user@test.test"}],
            }
        },
        headers={"Authorization": "Basic test-token"},
        timeout=15,
    )


def test_message_without_recipients_is_skipped(post: mock.Mock) -> None:
    assert send(make_email(to=[])) == 0
    post.assert_not_called()


@pytest.mark.parametrize(
    ("status_code", "content", "reason"),
    [
        (500, SUCCESS, "HTTP 500"),
        (200, b"<html></html>", "HTTP 200"),
        (200, b"[]", "HTTP 200"),
        (502, b"null", "HTTP 502"),
        (200, b'{"StatusId": -2, "StatusDescription": "Refused"}', "Refused"),
        (
            401,
            b'{"StatusId": -1, "StatusDescription": "Refused", "Data": null}',
            "Refused",
        ),
    ],
)
def test_failed_response_raises(
    post: mock.Mock, status_code: int, content: bytes, reason: str
) -> None:
    post.return_value = make_response(status_code, content)
    with pytest.raises(InforuAPIError, match=reason):
        send(make_email())


def test_connection_failure_raises(post: mock.Mock) -> None:
    post.side_effect = requests.ConnectionError()
    with pytest.raises(InforuAPIError):
        send(make_email())


def test_fail_silently_goes_on_to_the_next_message(post: mock.Mock) -> None:
    post.side_effect = [requests.ConnectionError(), make_response()]
    assert send(make_email(), make_email(), fail_silently=True) == 1
    assert post.call_count == 2


def test_backend_is_loaded_by_its_dotted_path() -> None:
    connection = get_connection(
        "django_inforu_email_backend.backend.InforuEmailBackend", fail_silently=True
    )
    assert isinstance(connection, InforuEmailBackend)
    assert connection.fail_silently is True
