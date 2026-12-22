"""Django email backend that sends through Inforu's mail API, a request per message."""

import base64
import logging
import mimetypes
from collections.abc import Sequence
from email.message import MIMEPart
from email.mime.base import MIMEBase
from email.utils import parseaddr
from typing import Any

import requests
from django.core.mail import EmailMessage
from django.core.mail.backends.base import BaseEmailBackend
from django.core.mail.message import EmailAttachment
from django.template.defaultfilters import linebreaksbr
from django.utils.html import escape

from django_inforu_email_backend.exceptions import (
    InforuAPIError,
    UnsupportedAttachmentError,
)
from django_inforu_email_backend.settings import load_settings

logger = logging.getLogger(__name__)

SUCCESS_STATUS_ID = 1
DEFAULT_ATTACHMENT_NAME = "attachment"


class InforuEmailBackend(BaseEmailBackend):
    """Sends each message as an Inforu campaign: every recipient gets their own copy."""

    def __init__(self, fail_silently: bool = False, **kwargs: Any) -> None:
        # Not passed on: Django 6.1 deprecates it in `BaseEmailBackend`.
        super().__init__(**kwargs)
        self.fail_silently = fail_silently
        self.config = load_settings()

    def send_messages(self, email_messages: Sequence[EmailMessage]) -> int:
        """Returns how many messages Inforu accepted."""
        sent_count = 0
        for message in email_messages:
            if not message.recipients():
                continue
            try:
                self._send(message)
            except InforuAPIError:
                if not self.fail_silently:
                    raise
            else:
                sent_count += 1
        return sent_count

    def _send(self, message: EmailMessage) -> None:
        try:
            response = requests.post(
                self.config.api_url,
                json=self._build_payload(message),
                headers={"Authorization": f"Basic {self.config.auth_token}"},
                timeout=self.config.timeout,
            )
        except requests.RequestException as error:
            raise InforuAPIError(f"Inforu request failed: {error}") from error
        self._check_response(response)

    def _build_payload(self, message: EmailMessage) -> dict[str, Any]:
        """The request's JSON. Optional fields that aren't set are left out."""
        from_name, from_address = parseaddr(message.from_email)
        data = {
            "CampaignName": self.config.campaign_name,
            "FromAddress": from_address,
            "FromName": from_name or from_address,
            # `str`: a lazy translation can't be turned into JSON.
            "Subject": str(message.subject),
            "Body": self._html_body(message),
            "IncludeContacts": [
                {"Email": self._bare_address(recipient)}
                for recipient in message.recipients()
            ],
        }
        if message.reply_to:
            # Inforu takes a single reply-to address.
            data["ReplyAddress"] = self._bare_address(message.reply_to[0])
        if message.attachments:
            data["Attachments"] = [self._attachment(a) for a in message.attachments]
        return {"Data": data}

    def _bare_address(self, address: str) -> str:
        """`user@example.com` out of `Name <user@example.com>`."""
        # One that can't be parsed is sent as it is, for Inforu to refuse.
        return parseaddr(address)[1] or address

    def _html_body(self, message: EmailMessage) -> str:
        """Inforu takes one HTML body, so a plain-text one is turned into HTML."""
        if message.content_subtype == "html":
            return str(message.body)
        for content, mimetype in getattr(message, "alternatives", []):
            if mimetype == "text/html":
                return str(content)
        return str(linebreaksbr(escape(message.body)))

    def _attachment(
        self, attachment: EmailAttachment | MIMEPart | MIMEBase
    ) -> dict[str, str]:
        """The file's content goes inside the request, base64 encoded."""
        if not isinstance(attachment, EmailAttachment):
            raise UnsupportedAttachmentError(
                "InforuEmailBackend can't send a raw MIME part; "
                "attach a filename and its content instead."
            )
        filename, content, mimetype = attachment
        if isinstance(content, str):
            content = content.encode()
        if not filename:
            # Django allows an attachment without a name.
            extension = mimetypes.guess_extension(mimetype) or ""
            filename = f"{DEFAULT_ATTACHMENT_NAME}{extension}"
        return {
            "Name": filename,
            "ContentType": mimetype,
            "FileData": base64.b64encode(content).decode("ascii"),
        }

    def _check_response(self, response: requests.Response) -> None:
        """Raises unless both the HTTP status and Inforu's `StatusId` say success."""
        try:
            result = response.json()
        except ValueError:  # not JSON, such as a proxy's error page
            result = {}
        if not isinstance(result, dict):
            result = {}
        if not response.ok or result.get("StatusId") != SUCCESS_STATUS_ID:
            reason = result.get("StatusDescription") or "no description"
            raise InforuAPIError(
                f"Inforu send failed: {reason} (HTTP {response.status_code})"
            )
        logger.info("Inforu accepted an email (RequestId=%s)", result.get("RequestId"))
