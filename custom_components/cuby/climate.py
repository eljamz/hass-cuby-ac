"""Climate platform for the Cuby integration."""
from __future__ import annotations

from typing import Any

from homeassistant.components.climate import (
    ATTR_HVAC_MODE,
    FAN_AUTO,
    FAN_HIGH,
    FAN_LOW,
    FAN_MEDIUM,
    ClimateEntity,
    ClimateEntityFeature,
    HVACMode,
)
from homeassistant.const import ATTR_TEMPERATURE, UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .api import CubyCommandTimeout, CubyError
from .coordinator import CubyConfigEntry, CubyCoordinator, to_float
from .entity import CubyEntity

# Home Assistant mode -> Cuby `mode`. Off is `power: off` instead.
HVAC_TO_CUBY = {
    HVACMode.COOL: "cool",
    HVACMode.HEAT: "heat",
    HVACMode.DRY: "dry",
    HVACMode.FAN_ONLY: "fan",
    HVACMode.AUTO: "auto",
}
CUBY_TO_HVAC = {v: k for k, v in HVAC_TO_CUBY.items()}

FAN_MODES = [FAN_AUTO, FAN_LOW, FAN_MEDIUM, FAN_HIGH]
# Vane positions as the API names them. Not every A/C supports them.
VERTICAL_VANE = ["auto", "off", "top", "topcenter", "center", "bottomcenter", "bottom"]
HORIZONTAL_VANE = [
    "auto", "off", "left", "leftcenter", "center", "rightcenter", "right", "sides",
]


async def async_setup_entry(
    hass: HomeAssistant,
    entry: CubyConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add a climate entity for every A/C controller."""
    coordinator = entry.runtime_data
    async_add_entities(
        CubyClimate(coordinator, device_id)
        for device_id, device in coordinator.data.items()
        if not device.is_gas
    )


class CubyClimate(CubyEntity, ClimateEntity):
    """An A/C controlled by a Cuby."""

    _attr_name = None
    _attr_hvac_modes = [HVACMode.OFF, *HVAC_TO_CUBY]
    _attr_fan_modes = FAN_MODES
    _attr_swing_modes = VERTICAL_VANE
    _attr_swing_horizontal_modes = HORIZONTAL_VANE
    _attr_temperature_unit = UnitOfTemperature.CELSIUS
    _attr_min_temp = 16
    _attr_max_temp = 30
    _attr_target_temperature_step = 1
    _attr_supported_features = (
        ClimateEntityFeature.TARGET_TEMPERATURE
        | ClimateEntityFeature.FAN_MODE
        | ClimateEntityFeature.SWING_MODE
        | ClimateEntityFeature.SWING_HORIZONTAL_MODE
        | ClimateEntityFeature.TURN_ON
        | ClimateEntityFeature.TURN_OFF
    )

    def __init__(self, coordinator: CubyCoordinator, device_id: str) -> None:
        super().__init__(coordinator, device_id)

    @property
    def _state(self) -> dict[str, Any]:
        device = self.device
        return (device.state or {}) if device else {}

    @property
    def available(self) -> bool:
        device = self.device
        return super().available and device is not None and device.state is not None

    @property
    def hvac_mode(self) -> HVACMode | None:
        state = self._state
        if state.get("power") == "off":
            return HVACMode.OFF
        return CUBY_TO_HVAC.get(state.get("mode"))

    @property
    def target_temperature(self) -> float | None:
        return to_float(self._state.get("temperature"))

    @property
    def current_temperature(self) -> float | None:
        return to_float(self.device.data.get("temperature")) if self.device else None

    @property
    def current_humidity(self) -> float | None:
        return to_float(self.device.data.get("humidity")) if self.device else None

    @property
    def fan_mode(self) -> str | None:
        return self._state.get("fan")

    @property
    def swing_mode(self) -> str | None:
        return self._state.get("verticalVane")

    @property
    def swing_horizontal_mode(self) -> str | None:
        return self._state.get("horizontalVane")

    async def _async_send(self, command: dict[str, Any]) -> None:
        try:
            new_state = await self.coordinator.api.async_send_command(
                self._device_id, command
            )
        except CubyCommandTimeout as err:
            raise HomeAssistantError(
                f"{self.device.name if self.device else self._device_id} "
                "did not acknowledge the command"
            ) from err
        except CubyError as err:
            raise HomeAssistantError(f"Could not send the command: {err}") from err
        # Prefer the state the Cuby reports; fall back to what was sent.
        sent = {k: v for k, v in command.items() if k != "type"}
        self.coordinator.apply_state(self._device_id, {**sent, **new_state})

    async def async_set_hvac_mode(self, hvac_mode: HVACMode) -> None:
        if hvac_mode == HVACMode.OFF:
            await self._async_send({"type": "power", "power": "off"})
            return
        await self._async_send(
            {"type": "mode", "power": "on", "mode": HVAC_TO_CUBY[hvac_mode]}
        )

    async def async_set_temperature(self, **kwargs: Any) -> None:
        if (hvac_mode := kwargs.get(ATTR_HVAC_MODE)) is not None:
            await self.async_set_hvac_mode(hvac_mode)
        if (temperature := kwargs.get(ATTR_TEMPERATURE)) is not None:
            temp = int(round(min(max(temperature, self.min_temp), self.max_temp)))
            await self._async_send({"type": "temperature", "temperature": temp})

    async def async_set_fan_mode(self, fan_mode: str) -> None:
        await self._async_send({"type": "fan", "fan": fan_mode})

    async def async_set_swing_mode(self, swing_mode: str) -> None:
        await self._async_send({"type": "verticalVane", "verticalVane": swing_mode})

    async def async_set_swing_horizontal_mode(self, swing_horizontal_mode: str) -> None:
        await self._async_send(
            {"type": "horizontalVane", "horizontalVane": swing_horizontal_mode}
        )

    async def async_turn_on(self) -> None:
        await self._async_send({"type": "power", "power": "on"})

    async def async_turn_off(self) -> None:
        await self._async_send({"type": "power", "power": "off"})
