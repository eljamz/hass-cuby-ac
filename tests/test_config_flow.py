"""Test the config flow."""
from homeassistant import config_entries
from homeassistant.const import CONF_PASSWORD, CONF_USERNAME
from homeassistant.data_entry_flow import FlowResultType

from custom_components.cuby.api import API_BASE
from custom_components.cuby.const import DOMAIN

from .conftest import USERNAME

INPUT = {CONF_USERNAME: USERNAME, CONF_PASSWORD: "secret"}


async def _start(hass):
    return await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )


async def test_create_entry(hass, cuby_api):
    result = await _start(hass)
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.flow.async_configure(result["flow_id"], INPUT)
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["data"] == INPUT
    assert result["result"].unique_id == USERNAME


async def test_invalid_auth(hass, aioclient_mock):
    aioclient_mock.post(f"{API_BASE}/token/{USERNAME}", status=401)
    result = await _start(hass)
    result = await hass.config_entries.flow.async_configure(result["flow_id"], INPUT)
    assert result["errors"] == {"base": "invalid_auth"}


async def test_no_devices(hass, aioclient_mock):
    aioclient_mock.post(f"{API_BASE}/token/{USERNAME}", json={"token": "tok"})
    aioclient_mock.get(f"{API_BASE}/devices", json=[])
    result = await _start(hass)
    result = await hass.config_entries.flow.async_configure(result["flow_id"], INPUT)
    assert result["errors"] == {"base": "no_devices"}


async def test_reauth(hass, config_entry, cuby_api):
    config_entry.add_to_hass(hass)
    result = await config_entry.start_reauth_flow(hass)
    assert result["step_id"] == "reauth_confirm"
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_PASSWORD: "new-secret"}
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reauth_successful"
    assert config_entry.data[CONF_PASSWORD] == "new-secret"
