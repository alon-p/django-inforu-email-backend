# django-inforu-email-backend

[![PyPI](https://img.shields.io/pypi/v/django-inforu-email-backend)](https://pypi.org/project/django-inforu-email-backend/)
[![Test](https://github.com/alon-p/django-inforu-email-backend/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/alon-p/django-inforu-email-backend/actions/workflows/test.yml)
[![License](https://img.shields.io/badge/license-BSD--3--Clause-blue)](https://github.com/alon-p/django-inforu-email-backend/blob/main/LICENSE)

A Django email backend that sends emails through [InforU](https://www.inforu.co.il/).

> This is an unofficial, community package. It is not affiliated with, endorsed by or
> supported by InforU. For problems with the package,
> [open an issue](https://github.com/alon-p/django-inforu-email-backend/issues) here.

## Install

```bash
pip install django-inforu-email-backend
# or
uv add django-inforu-email-backend
```

Requires Python 3.11+ and Django 5.2+.

## Prepare your InforU account

- Get your API token. The package sends it as `Authorization: Basic <token>`, so you need
  the part that comes after `Basic`, without the word itself.
- Ask InforU to whitelist the address you send from, and any reply-to address you use.

## Set the token

Keep the token out of your code. One way is an environment variable, set where your project
runs:

```bash
export INFORU_AUTH_TOKEN="your-token"
```

The package doesn't read this variable itself. Your settings pass it on, so you can use any
name or secret store you like.

## Choose the email backend

Check your Django version with `python -m django --version`, then add **one** of these to
`settings.py`.

Django 6.1 and later:

```python
MAILERS = {
    "default": {"BACKEND": "django_inforu_email_backend.backend.InforuEmailBackend"},
}
```

Django 5.2 and 6.0:

```python
EMAIL_BACKEND = "django_inforu_email_backend.backend.InforuEmailBackend"
```

You don't need to add anything to `INSTALLED_APPS`.

## Add the sender and token

Also in `settings.py`:

```python
import os

DEFAULT_FROM_EMAIL = "My Site <no-reply@example.com>"
INFORU = {"AUTH_TOKEN": os.environ["INFORU_AUTH_TOKEN"]}
```

`DEFAULT_FROM_EMAIL` is used for emails that don't set their own sender. Its address must be
one that InforU has whitelisted. `AUTH_TOKEN` is the only required key of `INFORU`; the
others are listed under [Settings](#settings).

## Send a test email

Open a shell with `python manage.py shell`, and run this with your own address:

```python
from django.core.mail import send_mail

send_mail(
    subject="Test",
    message="Hello from InforU",
    from_email=None,
    recipient_list=["you@example.com"],
)
```

`from_email=None` means `DEFAULT_FROM_EMAIL`.

This sends a real email. It returns `1` when InforU accepts it, and raises `InforuAPIError`
with the reason when it doesn't. Your existing `send_mail()` and `EmailMessage` code needs
no changes.

## Settings

All keys go in the `INFORU` dict in `settings.py`. Other keys in it are ignored.

### Minimal

Only the token is required:

```python
INFORU = {
    "AUTH_TOKEN": os.environ["INFORU_AUTH_TOKEN"],
}
```

### All settings

Every key the package reads. Apart from the token, leave out any you don't want to change:

```python
INFORU = {
    "AUTH_TOKEN": os.environ["INFORU_AUTH_TOKEN"],
    "EMAIL_CAMPAIGN_NAME": "My Site",
    "EMAIL_API_URL": "https://capi.inforu.co.il/api/v2/Umail/Message/Send",
    "REQUEST_TIMEOUT_SECONDS": 30,
}
```

### Reference

| Key                       | Required | Default                                              | Meaning                                   |
|---------------------------|----------|------------------------------------------------------|-------------------------------------------|
| `AUTH_TOKEN`              | yes      | none                                                 | Sent as `Authorization: Basic <token>`    |
| `EMAIL_CAMPAIGN_NAME`     | no       | `"Django"`                                           | Shown only in InforU's reports            |
| `EMAIL_API_URL`           | no       | `https://capi.inforu.co.il/api/v2/Umail/Message/Send` | InforU's send endpoint                    |
| `REQUEST_TIMEOUT_SECONDS` | no       | `15`                                                 | How long to wait for InforU, per message  |

## Good to know

- InforU must have the sender and reply-to addresses whitelisted.
- Only the first reply-to address is sent. Custom headers are not sent.
- InforU's API has a single `Body` field. If a message has an HTML version, that is what's
  sent, and the plain-text version isn't. A plain-text-only message is converted to HTML, so
  that its line breaks are kept.
- Attachments are sent inside the request, so large ones may need a longer
  `REQUEST_TIMEOUT_SECONDS`. Raw MIME parts (such as inline images) are not supported.

## Errors

All are in `django_inforu_email_backend.exceptions`.

| Exception                    | Raised when                                        | Hidden by `fail_silently` |
|------------------------------|----------------------------------------------------|---------------------------|
| `InforuAPIError`             | The request fails, or InforU refuses the email     | yes                       |
| `InforuConfigurationError`   | `INFORU["AUTH_TOKEN"]` is not set                  | no                        |
| `UnsupportedAttachmentError` | An attachment is a raw MIME part                   | no                        |

## Development

```bash
uv sync                      # install the dependencies
uv run pytest                # run the tests (nothing is sent to InforU)
uv run ruff check . --fix    # lint
uv run ruff format .         # format
```
