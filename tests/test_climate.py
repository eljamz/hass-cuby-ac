"""Test A/C commands."""
import pytest

from homeassistant.components.climate import (
    ATTR_FAN_MODE,
    ATTR_HVAC_MODE,
    ATTR_SWING_MODE,
    DOMAIN as CLIMATE_DOMAIN,
    SERVICE_SET_FAN_MODE,
    SERVICE_SET_HVAC_MODE,
    SERVICE_SET_SWING_MODE,
    SERVICE_SET_TEMPERATURE,
    HVACMode,
)
from homeassistant.const import ATTR_ENTITY_ID, ATTR_TEMPERATURE, SERVICE_TURN_OFF
from homeassistant.exceptions import HomeAssistantError

from custom_components.cuby.api import API_BASE

from .conftest import AC_ID, AC_STATE

ENTITY = "climate.bedroom"
STATE_URL = f"{API_BASE}/state/{AC_ID}"


@pytest.fixture
async def setup(hass, config_entry, cuby_api):
    config_entry.add_to_hass(hass)
    await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()
    return cuby_api


def _commands(mock):
    return [data for method, url, data, _ in mock.mock_calls
            if method == "POST" and str(url) == STATE_URL]


async def _call(hass, service, **data):
    await hass.services.async_call(
        CLIMATE_DOMAIN, service, {ATTR_ENTITY_ID: ENTITY, **data}, blocking=True
    )


def _ack(mock, **changes):
    mock.post(STATE_URL, json={"status": "ok", "payload": {**AC_STATE, **changes}})


async def test_set_hvac_mode_turns_on(hass, setup):
    _ack(setup, power="on", mode="cool")
    await _call(hass, SERVICE_SET_HVAC_MODE, **{ATTR_HVAC_MODE: HVACMode.COOL})
    assert _commands(setup) == [{"type": "mode", "power": "on", "mode": "cool"}]
    assert hass.states.get(ENTITY).state == HVACMode.COOL


async def test_fan_only_uses_api_name(hass, setup):
    _ack(setup, power="on", mode="fan")
    await _call(hass, SERVICE_SET_HVAC_MODE, **{ATTR_HVAC_MODE: HVACMode.FAN_ONLY})
    assert _commands(setup) == [{"type": "mode", "power": "on", "mode": "fan"}]
    assert hass.states.get(ENTITY).state == HVACMode.FAN_ONLY


async def test_turn_off(hass, setup):
    _ack(setup, power="off")
    await _call(hass, SERVICE_TURN_OFF)
    assert _commands(setup) == [{"type": "power", "power": "off"}]


async def test_set_temperature_sends_integer(hass, setup):
    _ack(setup, temperature=23)
    await _call(hass, SERVICE_SET_TEMPERATURE, **{ATTR_TEMPERATURE: 23.4})
    assert _commands(setup) == [{"type": "temperature", "temperature": 23}]
    assert hass.states.get(ENTITY).attributes["temperature"] == 23


async def test_fan_and_swing(hass, setup):
    _ack(setup)
    await _call(hass, SERVICE_SET_FAN_MODE, **{ATTR_FAN_MODE: "high"})
    await _call(hass, SERVICE_SET_SWING_MODE, **{ATTR_SWING_MODE: "bottom"})
    assert _commands(setup) == [
        {"type": "fan", "fan": "high"},
        {"type": "verticalVane", "verticalVane": "bottom"},
    ]


async def test_unacknowledged_command_raises(hass, setup):
    setup.post(STATE_URL, json={"status": "timeout"})
    with pytest.raises(HomeAssistantError, match="did not acknowledge"):
        await _call(hass, SERVICE_TURN_OFF)
    assert hass.states.get(ENTITY).state == HVACMode.OFF
