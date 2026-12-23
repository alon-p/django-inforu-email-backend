# django-inforu-email-backend

[![PyPI](https://img.shields.io/pypi/v/django-inforu-email-backend)](https://pypi.org/project/django-inforu-email-backend/)
[![Test](https://github.com/alon-p/django-inforu-email-backend/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/alon-p/django-inforu-email-backend/actions/workflows/test.yml)
[![License](https://img.shields.io/badge/license-BSD--3--Clause-blue)](https://github.com/alon-p/django-inforu-email-backend/blob/main/LICENSE)

A Django email backend that sends emails through [InforU](https://www.inforu.co.il/).

> This is an unofficial, community package. It is not affiliated with, endorsed by or
> supported by InforU. For problems with the package,
> [open an issue](https://github.com/alon-p/django-inforu-email-backend/issues) here.

## Quick start

Requires Python 3.11+ and Django 5.2+.

**1. Install the package**

```bash
pip install django-inforu-email-backend
# or
uv add django-inforu-email-backend
```

**2. Prepare your InforU account**

- Get your API token.
- Ask InforU to whitelist the address you send from, and any reply-to address you use.

**3. Add this to `settings.py`**

```python
import os

# Django 6.1 and later
MAILERS = {
    "default": {"BACKEND": "django_inforu_email_backend.backend.InforuEmailBackend"},
}
# Django 5.2 and 6.0: use this instead of MAILERS
# EMAIL_BACKEND = "django_inforu_email_backend.backend.InforuEmailBackend"

# The default sender. InforU must have this address whitelisted.
DEFAULT_FROM_EMAIL = "My Site <no-reply@example.com>"

INFORU = {
    "AUTH_TOKEN": os.environ["INFORU_AUTH_TOKEN"],
}
```

You don't need to add anything to `INSTALLED_APPS`. The optional `INFORU` keys are listed
under [Settings](#settings).

**4. Set the token where your project runs**

Use only the token itself, without the word `Basic`. If InforU shows you
`Authorization: Basic dXNlcjp0b2tlbg==`, then:

```bash
# Correct
export INFORU_AUTH_TOKEN="dXNlcjp0b2tlbg=="

# Wrong: the package adds "Basic" itself
# export INFORU_AUTH_TOKEN="Basic dXNlcjp0b2tlbg=="
```

The package doesn't read this variable itself. Your settings pass it on, so you can use any
name or secret store you like.

## Send an email

Use Django's own email API. Existing `send_mail()` and `EmailMessage` code needs no changes.
To try these examples, run `python manage.py shell` and use your own address. They send real
emails.

### With `send_mail`

```python
from django.core.mail import send_mail

send_mail(
    subject="Test",
    message="Hello from InforU",
    from_email=None,  # use DEFAULT_FROM_EMAIL
    recipient_list=["you@example.com"],
)
```

### With `EmailMessage`

Use it when you need more options, such as a reply-to address or attachments:

```python
from django.core.mail import EmailMessage

email = EmailMessage(
    subject="Your report",
    body="<h1>Hello</h1><p>Your report is attached.</p>",
    from_email=None,  # use DEFAULT_FROM_EMAIL
    to=["you@example.com"],
    reply_to=["support@example.com"],  # must be whitelisted by InforU
)
email.content_subtype = "html"  # leave out for a plain-text body
email.attach("report.csv", "name,total\nDana,42\n", "text/csv")
email.send()
```

Both return `1` when InforU accepts the email, and raise `InforuAPIError` with the reason
when it doesn't. See [Errors](#errors).

## Settings

All keys go in the `INFORU` dict in `settings.py`. Only `AUTH_TOKEN` is required, and keys
not listed here are ignored.

With every key set:

```python
INFORU = {
    "AUTH_TOKEN": os.environ["INFORU_AUTH_TOKEN"],
    "EMAIL_CAMPAIGN_NAME": "My Site",
    "EMAIL_API_URL": "https://capi.inforu.co.il/api/v2/Umail/Message/Send",
    "REQUEST_TIMEOUT_SECONDS": 30,
}
```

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

## Acknowledgements

This project was inspired by:

- [django-anymail](https://github.com/anymail/django-anymail), which provides Django email
  backends for many email service providers.
- Django's documentation on
  [writing a custom email backend](https://docs.djangoproject.com/en/stable/topics/email/#defining-a-custom-email-backend).
