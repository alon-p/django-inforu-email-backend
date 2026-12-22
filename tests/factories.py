"""Builds the emails and Inforu responses that the tests use."""

from typing import Any
from unittest import mock

import requests
from django.core.mail import EmailMessage

from django_inforu_email_backend.backend import InforuEmailBackend

SUCCESS = b'{"StatusId": 1, "StatusDescription": "Success", "RequestId": "id"}'


def make_response(
    status_code: int = 200, content: bytes = SUCCESS
) -> requests.Response:
    response = requests.Response()
    response.status_code = status_code
    response._content = content  # `Response` has no public way to set its body.
    return response


def make_email(cls: type[EmailMessage] = EmailMessage, **kwargs: Any) -> EmailMessage:
    return cls(
        **{"subject": "Subject", "body": "Hello", "to": ["user@test.test"], **kwargs}
    )


def send(*messages: EmailMessage, **backend_kwargs: Any) -> int:
    return InforuEmailBackend(**backend_kwargs).send_messages(messages)


def posted_data(post: mock.Mock) -> dict[str, Any]:
    post.assert_called_once()
    return post.call_args.kwargs["json"]["Data"]
