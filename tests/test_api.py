"""Test the API client's token handling."""
import pytest

from homeassistant.helpers.aiohttp_client import async_get_clientsession
from pytest_homeassistant_custom_component.test_util.aiohttp import (
    AiohttpClientMockResponse,
)

from custom_components.cuby.api import API_BASE, CubyAPI, CubyAuthError

from .conftest import AC_ID, USERNAME


async def test_renews_token_after_401(hass, aioclient_mock):
    tokens = iter(["old", "new"])
    async def token(method, url, data):
        return AiohttpClientMockResponse(method, url, json={"token": next(tokens)})

    async def state(method, url, data):
        # Only the second token is accepted.
        status = 200 if calls_with("new") else 401
        return AiohttpClientMockResponse(method, url, status=status, json={"power": "on"})

    def calls_with(tok):
        return any(h and h.get("Authorization") == f"Bearer {tok}"
                   for m, u, d, h in aioclient_mock.mock_calls if "/state/" in str(u))

    aioclient_mock.post(f"{API_BASE}/token/{USERNAME}", side_effect=token)
    aioclient_mock.get(f"{API_BASE}/state/{AC_ID}", side_effect=state)

    api = CubyAPI(async_get_clientsession(hass), USERNAME, "secret")
    assert await api.async_get_state(AC_ID) == {"power": "on"}
    token_calls = [c for c in aioclient_mock.mock_calls if "/token/" in str(c[1])]
    assert len(token_calls) == 2


async def test_wrong_password(hass, aioclient_mock):
    aioclient_mock.post(f"{API_BASE}/token/{USERNAME}", status=401)
    api = CubyAPI(async_get_clientsession(hass), USERNAME, "bad")
    with pytest.raises(CubyAuthError):
        await api.authenticate()


async def test_empty_gas_body_is_none(hass, aioclient_mock):
    aioclient_mock.post(f"{API_BASE}/token/{USERNAME}", json={"token": "tok"})
    aioclient_mock.get(f"{API_BASE}/history/gas/level/{AC_ID}", text="")
    api = CubyAPI(async_get_clientsession(hass), USERNAME, "secret")
    assert await api.async_get_gas_level(AC_ID) is None
