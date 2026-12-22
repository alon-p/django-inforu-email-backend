"""Fixtures for every test."""

from collections.abc import Iterator
from unittest import mock

import pytest

from tests.factories import make_response


@pytest.fixture(autouse=True)
def post() -> Iterator[mock.Mock]:
    """Replaces the network call in every test, so none can reach Inforu."""
    with mock.patch("requests.post", return_value=make_response()) as mocked:
        yield mocked
