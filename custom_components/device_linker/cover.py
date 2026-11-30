"""Combined covers (curtains, blinds, shades, garage doors)."""

from __future__ import annotations

from typing import Any

from homeassistant.components.cover import (
    ATTR_CURRENT_POSITION,
    ATTR_CURRENT_TILT_POSITION,
    ATTR_POSITION,
    ATTR_TILT_POSITION,
    CoverDeviceClass,
    CoverEntity,
    CoverEntityFeature,
    CoverState,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import ATTR_SUPPORTED_FEATURES
from homeassistant.core import HomeAssistant, State
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from ._platform import setup_combined
from .combined import CombinedEntity

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Add the combined covers."""
    setup_combined(hass, entry, async_add_entities, "cover", CombinedCover)


def _moving_or(*states: str):
    """A cover shows a command once it's moving that way or got there."""

    def shows(state: State) -> bool:
        return state.state in states

    return shows


def _at_position(position: int):
    def shows(state: State) -> bool:
        return (
            state.state in (CoverState.OPENING, CoverState.CLOSING)
            or state.attributes.get(ATTR_CURRENT_POSITION) == position
        )

    return shows


class CombinedCover(CombinedEntity, CoverEntity):
    """A cover shown and moved through whichever copy works."""

    @property
    def device_class(self) -> CoverDeviceClass | None:
        try:
            return CoverDeviceClass(self.attr("device_class"))
        except ValueError:
            return None

    @property
    def supported_features(self) -> CoverEntityFeature:
        return CoverEntityFeature(int(self.attr(ATTR_SUPPORTED_FEATURES) or 0))

    @property
    def current_cover_position(self) -> int | None:
        return self.attr(ATTR_CURRENT_POSITION)

    @property
    def current_cover_tilt_position(self) -> int | None:
        return self.attr(ATTR_CURRENT_TILT_POSITION)

    @property
    def is_closed(self) -> bool | None:
        if self.source is None or self.source.state not in (
            CoverState.OPEN,
            CoverState.CLOSED,
            CoverState.OPENING,
            CoverState.CLOSING,
        ):
            return None
        return self.source.state == CoverState.CLOSED

    @property
    def is_opening(self) -> bool:
        return self.source is not None and self.source.state == CoverState.OPENING

    @property
    def is_closing(self) -> bool:
        return self.source is not None and self.source.state == CoverState.CLOSING

    async def async_open_cover(self, **kwargs: Any) -> None:
        await self.async_command(
            "open_cover", shows=_moving_or(CoverState.OPENING, CoverState.OPEN)
        )

    async def async_close_cover(self, **kwargs: Any) -> None:
        await self.async_command(
            "close_cover", shows=_moving_or(CoverState.CLOSING, CoverState.CLOSED)
        )

    async def async_stop_cover(self, **kwargs: Any) -> None:
        await self.async_command("stop_cover")

    async def async_set_cover_position(self, **kwargs: Any) -> None:
        position = int(kwargs[ATTR_POSITION])
        await self.async_command(
            "set_cover_position",
            {ATTR_POSITION: position},
            shows=_at_position(position),
        )

    async def async_open_cover_tilt(self, **kwargs: Any) -> None:
        await self.async_command("open_cover_tilt")

    async def async_close_cover_tilt(self, **kwargs: Any) -> None:
        await self.async_command("close_cover_tilt")

    async def async_stop_cover_tilt(self, **kwargs: Any) -> None:
        await self.async_command("stop_cover_tilt")

    async def async_set_cover_tilt_position(self, **kwargs: Any) -> None:
        await self.async_command(
            "set_cover_tilt_position",
            {ATTR_TILT_POSITION: int(kwargs[ATTR_TILT_POSITION])},
        )
