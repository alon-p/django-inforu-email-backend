"""Tests of how an email is turned into Inforu's request."""

from email.message import MIMEPart
from unittest import mock

import pytest
from django.core.mail import EmailMultiAlternatives

from django_inforu_email_backend.exceptions import UnsupportedAttachmentError
from tests.factories import make_email, posted_data, send


def test_sender_without_a_name_is_named_by_its_address(post: mock.Mock) -> None:
    send(make_email(from_email="bare@test.test"))
    assert posted_data(post)["FromAddress"] == "bare@test.test"
    assert posted_data(post)["FromName"] == "bare@test.test"


def test_to_cc_and_bcc_are_all_contacts(post: mock.Mock) -> None:
    send(make_email(cc=["cc@test.test"], bcc=["bcc@test.test"]))
    assert posted_data(post)["IncludeContacts"] == [
        {"Email": "user@test.test"},
        {"Email": "cc@test.test"},
        {"Email": "bcc@test.test"},
    ]


def test_first_reply_to_is_sent(post: mock.Mock) -> None:
    send(make_email(reply_to=["reply@test.test", "second@test.test"]))
    assert posted_data(post)["ReplyAddress"] == "reply@test.test"


def test_names_are_removed_from_recipients_and_reply_to(post: mock.Mock) -> None:
    send(
        make_email(
            to=["User <user@test.test>"],
            cc=['"Last, First" <cc@test.test>'],
            bcc=["Bcc <bcc@test.test>"],
            reply_to=["Reply <reply@test.test>"],
        )
    )
    data = posted_data(post)
    assert data["IncludeContacts"] == [
        {"Email": "user@test.test"},
        {"Email": "cc@test.test"},
        {"Email": "bcc@test.test"},
    ]
    assert data["ReplyAddress"] == "reply@test.test"


def test_address_that_cannot_be_parsed_is_sent_as_is(post: mock.Mock) -> None:
    send(make_email(to=["<>"]))
    assert posted_data(post)["IncludeContacts"] == [{"Email": "<>"}]


def test_plain_text_body_is_turned_into_html(post: mock.Mock) -> None:
    send(make_email(body="a < b\nnext"))
    assert posted_data(post)["Body"] == "a &lt; b<br>next"


def test_html_body_is_sent_as_is(post: mock.Mock) -> None:
    email = make_email(body="<p>html</p>")
    email.content_subtype = "html"
    send(email)
    assert posted_data(post)["Body"] == "<p>html</p>"


def test_html_alternative_is_preferred(post: mock.Mock) -> None:
    email = make_email(EmailMultiAlternatives)
    email.attach_alternative("<p>html</p>", "text/html")
    send(email)
    assert posted_data(post)["Body"] == "<p>html</p>"


def test_attachments_are_base64_encoded(post: mock.Mock) -> None:
    email = make_email()
    email.attach("a.pdf", b"pdf-bytes", "application/pdf")
    email.attach("b.csv", "a,b")
    send(email)
    assert posted_data(post)["Attachments"] == [
        {"Name": "a.pdf", "ContentType": "application/pdf", "FileData": "cGRmLWJ5dGVz"},
        {"Name": "b.csv", "ContentType": "text/csv", "FileData": "YSxi"},
    ]


@pytest.mark.parametrize(
    ("mimetype", "name"),
    [("application/pdf", "attachment.pdf"), ("application/x-unknown", "attachment")],
)
def test_attachment_without_a_name_gets_one(
    post: mock.Mock, mimetype: str, name: str
) -> None:
    email = make_email()
    email.attach(None, b"bytes", mimetype)
    send(email)
    assert posted_data(post)["Attachments"][0]["Name"] == name


def test_raw_mime_part_is_refused(post: mock.Mock) -> None:
    email = make_email()
    email.attachments.append(MIMEPart())
    with pytest.raises(UnsupportedAttachmentError):
        send(email)
    post.assert_not_called()
