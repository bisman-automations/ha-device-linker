"""Combined fans."""

from __future__ import annotations

from typing import Any

from homeassistant.components.fan import (
    ATTR_DIRECTION,
    ATTR_OSCILLATING,
    ATTR_PERCENTAGE,
    ATTR_PERCENTAGE_STEP,
    ATTR_PRESET_MODE,
    ATTR_PRESET_MODES,
    FanEntity,
    FanEntityFeature,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import ATTR_SUPPORTED_FEATURES, STATE_OFF, STATE_ON
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from ._platform import setup_combined
from .combined import CombinedEntity

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Add the combined fans."""
    setup_combined(hass, entry, async_add_entities, "fan", CombinedFan)


class CombinedFan(CombinedEntity, FanEntity):
    """A fan shown and controlled through whichever copy works."""

    @property
    def supported_features(self) -> FanEntityFeature:
        return FanEntityFeature(int(self.attr(ATTR_SUPPORTED_FEATURES) or 0))

    @property
    def is_on(self) -> bool | None:
        if self.source is None or self.source.state not in (STATE_ON, STATE_OFF):
            return None
        return self.source.state == STATE_ON

    @property
    def percentage(self) -> int | None:
        return self.attr(ATTR_PERCENTAGE)

    @property
    def speed_count(self) -> int:
        step = self.attr(ATTR_PERCENTAGE_STEP)
        if isinstance(step, (int, float)) and step > 0:
            return max(1, round(100 / step))
        return 100

    @property
    def preset_mode(self) -> str | None:
        return self.attr(ATTR_PRESET_MODE)

    @property
    def preset_modes(self) -> list[str] | None:
        return self.attr(ATTR_PRESET_MODES)

    @property
    def oscillating(self) -> bool | None:
        return self.attr(ATTR_OSCILLATING)

    @property
    def current_direction(self) -> str | None:
        return self.attr(ATTR_DIRECTION)

    async def async_turn_on(
        self,
        percentage: int | None = None,
        preset_mode: str | None = None,
        **kwargs: Any,
    ) -> None:
        data: dict[str, Any] = {}
        if percentage is not None:
            data[ATTR_PERCENTAGE] = percentage
        if preset_mode is not None:
            data[ATTR_PRESET_MODE] = preset_mode
        await self.async_command("turn_on", data, shows=lambda s: s.state == STATE_ON)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.async_command("turn_off", shows=lambda s: s.state == STATE_OFF)

    async def async_set_percentage(self, percentage: int) -> None:
        if percentage == 0:
            await self.async_turn_off()
            return
        await self.async_command(
            "set_percentage",
            {ATTR_PERCENTAGE: percentage},
            shows=lambda s: s.state == STATE_ON,
        )

    async def async_set_preset_mode(self, preset_mode: str) -> None:
        await self.async_command(
            "set_preset_mode",
            {ATTR_PRESET_MODE: preset_mode},
            shows=lambda s: s.attributes.get(ATTR_PRESET_MODE) == preset_mode,
        )

    async def async_oscillate(self, oscillating: bool) -> None:
        await self.async_command("oscillate", {ATTR_OSCILLATING: oscillating})

    async def async_set_direction(self, direction: str) -> None:
        await self.async_command("set_direction", {ATTR_DIRECTION: direction})
