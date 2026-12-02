"""Base entity for the Cuby integration."""
from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import CubyCoordinator, CubyDevice


class CubyEntity(CoordinatorEntity[CubyCoordinator]):
    """An entity that belongs to one Cuby."""

    _attr_has_entity_name = True

    def __init__(
        self, coordinator: CubyCoordinator, device_id: str, key: str | None = None
    ) -> None:
        super().__init__(coordinator)
        self._device_id = device_id
        # The climate entity keeps the bare device ID it had in version 1.
        self._attr_unique_id = device_id if key is None else f"{device_id}_{key}"
        device = coordinator.data[device_id]
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, device_id)},
            name=device.name,
            manufacturer="Cuby",
            model=str(device.model) if device.model is not None else None,
            sw_version=device.info.get("firmwareVersion"),
            serial_number=device_id,
        )

    @property
    def device(self) -> CubyDevice | None:
        return self.coordinator.data.get(self._device_id)

    @property
    def available(self) -> bool:
        device = self.device
        return super().available and device is not None and device.online
