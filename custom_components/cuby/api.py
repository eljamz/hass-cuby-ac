"""Client for the Cuby cloud API v2.

Spec: https://cuby.cloud/cuby/docs/api/v2/ (cuby.yml, version 2.1.0).
"""
from __future__ import annotations

import json
import logging
import time
from typing import Any
from urllib.parse import quote

import aiohttp

_LOGGER = logging.getLogger(__name__)

API_BASE = "https://cuby.cloud/api/v2"
REQUEST_TIMEOUT = aiohttp.ClientTimeout(total=30)
# The API issues one-hour tokens by default; renew this long before expiry.
TOKEN_REFRESH_MARGIN = 300
DEFAULT_TOKEN_LIFETIME = 3600


class CubyError(Exception):
    """Base error for the Cuby API."""


class CubyConnectionError(CubyError):
    """The API could not be reached or returned an unexpected error."""


class CubyAuthError(CubyError):
    """The credentials or token were rejected."""


class CubyCommandTimeout(CubyError):
    """The Cuby did not acknowledge an A/C command."""


class CubyAPI:
    """Cuby API client."""

    def __init__(
        self, session: aiohttp.ClientSession, username: str, password: str
    ) -> None:
        """Initialize the client with Home Assistant's shared session."""
        self._session = session
        self._username = username
        self._password = password
        self._token: str | None = None
        self._token_expires_at = 0.0

    async def authenticate(self) -> None:
        """Exchange the email and password for a token."""
        url = f"{API_BASE}/token/{quote(self._username, safe='@')}"
        try:
            async with self._session.post(
                url, json={"password": self._password}, timeout=REQUEST_TIMEOUT
            ) as resp:
                if resp.status == 401:
                    raise CubyAuthError("Wrong email or password")
                resp.raise_for_status()
                data = await resp.json(content_type=None)
        except aiohttp.ClientError as err:
            raise CubyConnectionError(f"Error getting a token: {err}") from err
        except TimeoutError as err:
            raise CubyConnectionError("Timed out getting a token") from err

        token = (data or {}).get("token")
        if not token:
            raise CubyAuthError("The API did not return a token")
        lifetime = (data or {}).get("expiration") or DEFAULT_TOKEN_LIFETIME
        self._token = token
        self._token_expires_at = time.monotonic() + float(lifetime)

    def _token_valid(self) -> bool:
        return (
            self._token is not None
            and time.monotonic() < self._token_expires_at - TOKEN_REFRESH_MARGIN
        )

    async def _request(
        self,
        method: str,
        path: str,
        *,
        json_body: dict[str, Any] | None = None,
        params: dict[str, str] | None = None,
    ) -> Any:
        """Make an authenticated request, renewing the token once on a 401."""
        if not self._token_valid():
            await self.authenticate()

        for attempt in range(2):
            try:
                async with self._session.request(
                    method,
                    f"{API_BASE}{path}",
                    headers={"Authorization": f"Bearer {self._token}"},
                    json=json_body,
                    params=params,
                    timeout=REQUEST_TIMEOUT,
                ) as resp:
                    if resp.status == 401:
                        if attempt == 0:
                            _LOGGER.debug("Token rejected on %s, renewing it", path)
                            await self.authenticate()
                            continue
                        raise CubyAuthError(f"Access denied to {path}")
                    resp.raise_for_status()
                    text = await resp.text()
            except aiohttp.ClientError as err:
                raise CubyConnectionError(f"Error calling {path}: {err}") from err
            except TimeoutError as err:
                raise CubyConnectionError(f"Timed out calling {path}") from err

            # Some endpoints (gas level) answer 200 with an empty body.
            if not text.strip():
                return None
            try:
                return json.loads(text)
            except ValueError as err:
                raise CubyConnectionError(f"Invalid JSON from {path}") from err

        raise CubyAuthError(f"Access denied to {path}")  # pragma: no cover

    async def async_get_devices(self) -> list[dict[str, Any]]:
        """Return every Cuby on the account."""
        return await self._request("GET", "/devices") or []

    async def async_get_state(self, device_id: str) -> dict[str, Any]:
        """Return the last A/C state of a Cuby."""
        return await self._request("GET", f"/state/{device_id}") or {}

    async def async_send_command(
        self, device_id: str, command: dict[str, Any]
    ) -> dict[str, Any]:
        """Send an A/C command and return the new state the Cuby reports.

        Fields left out of the command keep their last value.
        """
        result = await self._request(
            "POST", f"/state/{device_id}", json_body=command
        ) or {}
        if result.get("status") != "ok":
            raise CubyCommandTimeout(
                f"Cuby {device_id} did not acknowledge the command"
            )
        return result.get("payload") or {}

    async def async_get_gas_level(self, device_id: str) -> dict[str, Any] | None:
        """Return the latest gas reading of a Cuby Helios, or None."""
        return await self._request("GET", f"/history/gas/level/{device_id}")
