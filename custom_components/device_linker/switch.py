"""Combined switches (outlets, plugs)."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchDeviceClass, SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import STATE_OFF, STATE_ON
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
    """Add the combined switches."""
    setup_combined(hass, entry, async_add_entities, "switch", CombinedSwitch)


class CombinedSwitch(CombinedEntity, SwitchEntity):
    """A switch shown and switched through whichever copy works."""

    @property
    def is_on(self) -> bool | None:
        if self.source is None or self.source.state not in (STATE_ON, STATE_OFF):
            return None
        return self.source.state == STATE_ON

    @property
    def device_class(self) -> SwitchDeviceClass | None:
        try:
            return SwitchDeviceClass(self.attr("device_class"))
        except ValueError:
            return None

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.async_command("turn_on", shows=lambda s: s.state == STATE_ON)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.async_command("turn_off", shows=lambda s: s.state == STATE_OFF)
