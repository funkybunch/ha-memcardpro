"""Test the MemCard Pro API client."""

from collections.abc import Iterator
from typing import Any, Self

import pytest

from custom_components.memcardpro.api import (
    MemCardProApi,
    MemCardProTimeoutError,
)


class FakeResponse:
    """Provide an aiohttp response context manager."""

    def __init__(self, outcome: dict[str, Any] | BaseException) -> None:
        """Initialize a response."""
        self._outcome = outcome

    async def __aenter__(self) -> Self:
        """Raise request errors while entering the response context."""
        if isinstance(self._outcome, BaseException):
            raise self._outcome
        return self

    async def __aexit__(self, *_args: object) -> None:
        """Exit the response context."""

    def raise_for_status(self) -> None:
        """Accept successful fake responses."""

    async def json(self) -> dict[str, Any]:
        """Return the response payload."""
        assert isinstance(self._outcome, dict)
        return self._outcome


class FakeSession:
    """Provide queued aiohttp responses."""

    def __init__(self, outcomes: list[dict[str, Any] | BaseException]) -> None:
        """Initialize queued outcomes."""
        self._outcomes: Iterator[dict[str, Any] | BaseException] = iter(outcomes)
        self.requests = 0

    def request(self, *_args: Any, **_kwargs: Any) -> FakeResponse:
        """Return the next queued response."""
        self.requests += 1
        return FakeResponse(next(self._outcomes))


async def test_timeout_budget_is_shared_between_endpoints() -> None:
    """Count timeouts across endpoint calls and disconnect on the third."""
    session = FakeSession(
        [
            {"version": "3.0.3"},
            TimeoutError(),
            TimeoutError(),
            TimeoutError(),
            {"version": "3.0.3"},
        ]
    )
    api = MemCardProApi("192.0.2.1", session)

    await api.async_get_firmware()
    assert api.connected

    for request in (api.async_get_current_state, api.async_get_settings):
        with pytest.raises(MemCardProTimeoutError):
            await request()
        assert api.connected

    with pytest.raises(MemCardProTimeoutError, match="timed out 3 times"):
        await api.async_get_firmware()
    assert not api.connected

    await api.async_get_settings()
    assert api.connected
    assert session.requests == 5


async def test_post_retries_do_not_occur_inside_one_call() -> None:
    """Leave endpoint retry scheduling to Home Assistant coordinators."""
    session = FakeSession([TimeoutError()])
    api = MemCardProApi("192.0.2.1", session)

    with pytest.raises(MemCardProTimeoutError):
        await api.async_set_channel(2)

    assert session.requests == 1
