"""Binary sensor platform for the Cuby integration."""
from __future__ import annotations

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import CubyConfigEntry
from .entity import CubyEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: CubyConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add a connectivity sensor for every Cuby."""
    coordinator = entry.runtime_data
    async_add_entities(
        CubyOnlineSensor(coordinator, device_id) for device_id in coordinator.data
    )


class CubyOnlineSensor(CubyEntity, BinarySensorEntity):
    """Whether the Cuby is connected to the cloud."""

    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator, device_id: str) -> None:
        super().__init__(coordinator, device_id, "online")

    @property
    def available(self) -> bool:
        # Stays available while the cloud answers, so it can show "offline".
        return self.coordinator.last_update_success and self.device is not None

    @property
    def is_on(self) -> bool | None:
        return self.device.online if self.device else None
