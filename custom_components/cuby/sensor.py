"""Sensor platform for the Cuby integration."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import (
    PERCENTAGE,
    SIGNAL_STRENGTH_DECIBELS_MILLIWATT,
    EntityCategory,
    UnitOfTemperature,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.typing import StateType

from .coordinator import CubyConfigEntry, CubyCoordinator, CubyDevice, to_float
from .entity import CubyEntity


def _gas_level(device: CubyDevice) -> float | None:
    # Negative levels mean no valid reading (-1 removed, -2 error, -3 no value).
    level = to_float((device.gas or {}).get("level"))
    return level if level is not None and level >= 0 else None


@dataclass(frozen=True, kw_only=True)
class CubySensorDescription(SensorEntityDescription):
    """Describes a Cuby sensor."""

    value_fn: Callable[[CubyDevice], StateType]
    exists_fn: Callable[[CubyDevice], bool]


SENSORS: tuple[CubySensorDescription, ...] = (
    CubySensorDescription(
        key="temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: to_float(d.data.get("temperature")),
        exists_fn=lambda d: not d.is_gas,
    ),
    CubySensorDescription(
        key="humidity",
        device_class=SensorDeviceClass.HUMIDITY,
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: to_float(d.data.get("humidity")),
        exists_fn=lambda d: not d.is_gas,
    ),
    CubySensorDescription(
        key="wifi",
        device_class=SensorDeviceClass.SIGNAL_STRENGTH,
        native_unit_of_measurement=SIGNAL_STRENGTH_DECIBELS_MILLIWATT,
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda d: to_float(d.data.get("rssi")),
        exists_fn=lambda d: True,
    ),
    CubySensorDescription(
        key="gas",
        translation_key="gas_level",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_gas_level,
        exists_fn=lambda d: d.is_gas,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: CubyConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the sensors that apply to each Cuby."""
    coordinator = entry.runtime_data
    async_add_entities(
        CubySensor(coordinator, device_id, description)
        for device_id, device in coordinator.data.items()
        for description in SENSORS
        if description.exists_fn(device)
    )


class CubySensor(CubyEntity, SensorEntity):
    """A reading from a Cuby."""

    entity_description: CubySensorDescription

    def __init__(
        self,
        coordinator: CubyCoordinator,
        device_id: str,
        description: CubySensorDescription,
    ) -> None:
        super().__init__(coordinator, device_id, description.key)
        self.entity_description = description

    @property
    def native_value(self) -> StateType:
        device = self.device
        return self.entity_description.value_fn(device) if device else None
