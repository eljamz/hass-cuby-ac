"""Data update coordinator for the Cuby integration."""
from __future__ import annotations

import asyncio
from dataclasses import dataclass, field, replace
import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import CubyAPI, CubyAuthError, CubyError
from .const import DOMAIN, GAS_MODELS, UPDATE_INTERVAL

_LOGGER = logging.getLogger(__name__)


def to_float(value: Any) -> float | None:
    """Convert the API's numeric strings to float."""
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


@dataclass
class CubyDevice:
    """One Cuby and its latest readings."""

    info: dict[str, Any]
    # Last A/C state (A/C controllers only); None if it could not be read.
    state: dict[str, Any] | None = None
    # Latest gas reading (gas sensors only).
    gas: dict[str, Any] | None = None
    data: dict[str, Any] = field(init=False)

    def __post_init__(self) -> None:
        self.data = self.info.get("data") or {}

    @property
    def id(self) -> str:
        return self.info["id"]

    @property
    def name(self) -> str:
        return self.info.get("name") or f"Cuby {self.id}"

    @property
    def model(self) -> Any:
        return self.info.get("model")

    @property
    def is_gas(self) -> bool:
        return self.model in GAS_MODELS

    @property
    def online(self) -> bool:
        return self.info.get("status") == "online"


type CubyConfigEntry = ConfigEntry[CubyCoordinator]


class CubyCoordinator(DataUpdateCoordinator[dict[str, CubyDevice]]):
    """Polls the account's Cubys in one place for every entity."""

    config_entry: CubyConfigEntry

    def __init__(
        self, hass: HomeAssistant, entry: CubyConfigEntry, api: CubyAPI
    ) -> None:
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=UPDATE_INTERVAL,
        )
        self.api = api

    async def _async_update_data(self) -> dict[str, CubyDevice]:
        try:
            infos = await self.api.async_get_devices()
        except CubyAuthError as err:
            raise ConfigEntryAuthFailed(str(err)) from err
        except CubyError as err:
            raise UpdateFailed(str(err)) from err

        devices = await asyncio.gather(
            *(self._async_fetch_device(info) for info in infos if info.get("id"))
        )
        return {device.id: device for device in devices}

    async def _async_fetch_device(self, info: dict[str, Any]) -> CubyDevice:
        device = CubyDevice(info)
        try:
            if device.is_gas:
                device.gas = await self.api.async_get_gas_level(device.id)
            else:
                device.state = await self.api.async_get_state(device.id)
        except CubyError as err:
            _LOGGER.warning("Could not read Cuby %s (%s): %s", device.name, device.id, err)
        return device

    def apply_state(self, device_id: str, new_state: dict[str, Any]) -> None:
        """Merge the state returned by a command and refresh the entities."""
        if self.data is None or device_id not in self.data:
            return
        device = self.data[device_id]
        merged = {**(device.state or {}), **new_state}
        self.data[device_id] = replace(device, state=merged)
        self.async_update_listeners()
