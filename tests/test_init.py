"""Test setting up the integration and the entities it creates."""
from homeassistant.components.climate import HVACMode
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import STATE_OFF, STATE_ON, STATE_UNAVAILABLE
from homeassistant.helpers import entity_registry as er

from custom_components.cuby.api import API_BASE

from .conftest import AC_ID, GAS_ID, USERNAME


async def _setup(hass, config_entry):
    config_entry.add_to_hass(hass)
    await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()


async def test_setup_creates_entities(hass, config_entry, cuby_api):
    await _setup(hass, config_entry)
    assert config_entry.state is ConfigEntryState.LOADED

    climate = hass.states.get("climate.bedroom")
    assert climate.state == HVACMode.OFF  # power "off" wins over mode "heat"
    assert climate.attributes["temperature"] == 26
    assert climate.attributes["current_temperature"] == 25.7
    assert climate.attributes["current_humidity"] == 54.2
    assert climate.attributes["fan_mode"] == "auto"
    assert climate.attributes["swing_mode"] == "auto"

    assert hass.states.get("sensor.bedroom_temperature").state == "25.7"
    assert hass.states.get("sensor.bedroom_humidity").state == "54.2"
    assert hass.states.get("sensor.bedroom_signal_strength").state == "-79.0"
    assert hass.states.get("binary_sensor.bedroom_connectivity").state == STATE_ON

    # The offline A/C is unavailable but still reports that it is offline.
    assert hass.states.get("climate.living_room").state == STATE_UNAVAILABLE
    assert hass.states.get("binary_sensor.living_room_connectivity").state == STATE_OFF

    # The gas tank gets a gas sensor and no climate or room sensors.
    assert hass.states.get("sensor.gas_tank_gas_level").state == "63.5"
    assert hass.states.get("climate.gas_tank") is None
    assert hass.states.get("sensor.gas_tank_temperature") is None

    # Unique IDs from version 1 are kept for the climate and gas entities.
    registry = er.async_get(hass)
    assert registry.async_get("climate.bedroom").unique_id == AC_ID
    assert registry.async_get("sensor.gas_tank_gas_level").unique_id == f"{GAS_ID}_gas"


async def test_invalid_gas_reading_is_unknown(hass, config_entry, cuby_api):
    cuby_api.clear_requests()
    cuby_api.post(f"{API_BASE}/token/{USERNAME}", json={"token": "tok"})
    from .conftest import DEVICES
    cuby_api.get(f"{API_BASE}/devices", json=[DEVICES[2]])
    cuby_api.get(f"{API_BASE}/history/gas/level/{GAS_ID}", json={"level": -2, "timestamp": -1})
    await _setup(hass, config_entry)
    assert hass.states.get("sensor.gas_tank_gas_level").state == "unknown"


async def test_wrong_password_starts_reauth(hass, config_entry, aioclient_mock):
    aioclient_mock.post(f"{API_BASE}/token/{USERNAME}", status=401)
    await _setup(hass, config_entry)
    assert config_entry.state is ConfigEntryState.SETUP_ERROR
    flows = hass.config_entries.flow.async_progress()
    assert [f["context"]["source"] for f in flows] == ["reauth"]


async def test_unload(hass, config_entry, cuby_api):
    await _setup(hass, config_entry)
    assert await hass.config_entries.async_unload(config_entry.entry_id)
    assert config_entry.state is ConfigEntryState.NOT_LOADED
