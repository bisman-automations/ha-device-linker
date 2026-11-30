"""Combined lights."""

from __future__ import annotations

from typing import Any

from homeassistant.components.light import (
    ATTR_BRIGHTNESS,
    ATTR_COLOR_MODE,
    ATTR_COLOR_TEMP_KELVIN,
    ATTR_EFFECT,
    ATTR_EFFECT_LIST,
    ATTR_HS_COLOR,
    ATTR_MAX_COLOR_TEMP_KELVIN,
    ATTR_MIN_COLOR_TEMP_KELVIN,
    ATTR_RGB_COLOR,
    ATTR_RGBW_COLOR,
    ATTR_RGBWW_COLOR,
    ATTR_SUPPORTED_COLOR_MODES,
    ATTR_XY_COLOR,
    ColorMode,
    LightEntity,
    LightEntityFeature,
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
    """Add the combined lights."""
    setup_combined(hass, entry, async_add_entities, "light", CombinedLight)


def _tuple(value: Any) -> tuple | None:
    return tuple(value) if isinstance(value, (list, tuple)) else None


class CombinedLight(CombinedEntity, LightEntity):
    """A light shown and controlled through whichever copy works.

    Its abilities (color modes, effects) and its look both come from the
    copy being shown, so they always agree.
    """

    @property
    def is_on(self) -> bool | None:
        if self.source is None or self.source.state not in (STATE_ON, STATE_OFF):
            return None
        return self.source.state == STATE_ON

    @property
    def supported_color_modes(self) -> set[ColorMode] | None:
        modes = set()
        for mode in self.attr(ATTR_SUPPORTED_COLOR_MODES) or []:
            try:
                modes.add(ColorMode(mode))
            except ValueError:
                continue
        return modes or {ColorMode.ONOFF}

    @property
    def color_mode(self) -> ColorMode | None:
        try:
            mode = ColorMode(self.attr(ATTR_COLOR_MODE))
        except ValueError:
            mode = None
        modes = self.supported_color_modes or {ColorMode.ONOFF}
        if mode in modes:
            return mode
        # Off, or a copy that didn't say: a mode it supports.
        return next(iter(sorted(modes)), ColorMode.ONOFF)

    @property
    def supported_features(self) -> LightEntityFeature:
        return LightEntityFeature(int(self.attr(ATTR_SUPPORTED_FEATURES) or 0))

    @property
    def brightness(self) -> int | None:
        return self.attr(ATTR_BRIGHTNESS)

    @property
    def hs_color(self) -> tuple[float, float] | None:
        return _tuple(self.attr(ATTR_HS_COLOR))

    @property
    def rgb_color(self) -> tuple[int, int, int] | None:
        return _tuple(self.attr(ATTR_RGB_COLOR))

    @property
    def rgbw_color(self) -> tuple[int, int, int, int] | None:
        return _tuple(self.attr(ATTR_RGBW_COLOR))

    @property
    def rgbww_color(self) -> tuple[int, int, int, int, int] | None:
        return _tuple(self.attr(ATTR_RGBWW_COLOR))

    @property
    def xy_color(self) -> tuple[float, float] | None:
        return _tuple(self.attr(ATTR_XY_COLOR))

    @property
    def color_temp_kelvin(self) -> int | None:
        return self.attr(ATTR_COLOR_TEMP_KELVIN)

    @property
    def min_color_temp_kelvin(self) -> int:
        return self.attr(ATTR_MIN_COLOR_TEMP_KELVIN) or 2000

    @property
    def max_color_temp_kelvin(self) -> int:
        return self.attr(ATTR_MAX_COLOR_TEMP_KELVIN) or 6535

    @property
    def effect_list(self) -> list[str] | None:
        return self.attr(ATTR_EFFECT_LIST)

    @property
    def effect(self) -> str | None:
        return self.attr(ATTR_EFFECT)

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.async_command(
            "turn_on", dict(kwargs), shows=lambda s: s.state == STATE_ON
        )

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.async_command(
            "turn_off", dict(kwargs), shows=lambda s: s.state == STATE_OFF
        )
