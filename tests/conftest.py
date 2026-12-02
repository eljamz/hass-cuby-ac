"""Fixtures for Cuby tests, shaped like real API responses."""
from __future__ import annotations

import copy

import pytest

from homeassistant.const import CONF_PASSWORD, CONF_USERNAME
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.cuby.api import API_BASE
from custom_components.cuby.const import DOMAIN

pytest_plugins = "pytest_homeassistant_custom_component"

USERNAME = "user@example.com"
AC_ID = "aaaaaaaaaa01"
AC2_ID = "aaaaaaaaaa02"
GAS_ID = "aaaaaaaaaa03"

DEVICES = [
    {
        "id": AC_ID, "model": 200, "firmwareVersion": "2.04.02-1.02.01",
        "owner": USERNAME, "name": "Bedroom", "timezone": "America/Mexico_City",
        "status": "online",
        "data": {"humidity": "54.2", "mode": "G", "rssi": "-79",
                 "temperature": "25.7", "timestamp": "1796246074", "uptime": "71940"},
    },
    {
        "id": AC2_ID, "model": 400, "firmwareVersion": "10677",
        "owner": USERNAME, "name": "Living room", "timezone": "America/Mexico_City",
        "status": "offline",
        "data": {"humidity": "56.2", "rssi": "-51", "temperature": "22.1",
                 "timestamp": "1796246055", "uptime": "4208187"},
    },
    {
        "id": GAS_ID, "model": 440, "firmwareVersion": "11500",
        "owner": USERNAME, "name": "Gas tank", "timezone": "America/Mexico_City",
        "status": "online",
        "data": {"humidity": "0", "rssi": "-56", "temperature": "0",
                 "timestamp": "1796245341", "uptime": "21918"},
    },
]

AC_STATE = {
    "display": "off", "eco": "off", "fan": "auto", "horizontalVane": "off",
    "long": "off", "mode": "heat", "power": "off", "temperature": 26,
    "turbo": "off", "units": "c", "verticalVane": "auto", "z": "a",
}

GAS_LEVEL = {"level": 63.5, "timestamp": "2026-12-02T09:00:00-06:00"}


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    """Let Home Assistant load the integration from custom_components."""
    yield


@pytest.fixture
def config_entry() -> MockConfigEntry:
    return MockConfigEntry(
        domain=DOMAIN,
        title=USERNAME,
        unique_id=USERNAME,
        data={CONF_USERNAME: USERNAME, CONF_PASSWORD: "secret"},
    )


@pytest.fixture
def cuby_api(aioclient_mock: AiohttpClientMocker) -> AiohttpClientMocker:
    """Mock the Cuby cloud with three devices."""
    aioclient_mock.post(
        f"{API_BASE}/token/{USERNAME}",
        json={"token": "tok", "expiration": 3600, "status": "ok"},
    )
    aioclient_mock.get(f"{API_BASE}/devices", json=copy.deepcopy(DEVICES))
    for device_id in (AC_ID, AC2_ID):
        aioclient_mock.get(f"{API_BASE}/state/{device_id}", json=dict(AC_STATE))
    aioclient_mock.get(f"{API_BASE}/history/gas/level/{GAS_ID}", json=GAS_LEVEL)
    return aioclient_mock
