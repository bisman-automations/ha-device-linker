"""Combined locks."""

from __future__ import annotations

from typing import Any

from homeassistant.components.lock import LockEntity, LockEntityFeature, LockState
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import ATTR_CODE, ATTR_SUPPORTED_FEATURES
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
    """Add the combined locks."""
    setup_combined(hass, entry, async_add_entities, "lock", CombinedLock)


def _code(kwargs: dict[str, Any]) -> dict[str, Any]:
    return {ATTR_CODE: kwargs[ATTR_CODE]} if kwargs.get(ATTR_CODE) else {}


class CombinedLock(CombinedEntity, LockEntity):
    """A lock shown and worked through whichever copy works."""

    def _is(self, state: str) -> bool:
        return self.source is not None and self.source.state == state

    @property
    def supported_features(self) -> LockEntityFeature:
        return LockEntityFeature(int(self.attr(ATTR_SUPPORTED_FEATURES) or 0))

    @property
    def code_format(self) -> str | None:
        return self.attr("code_format")

    @property
    def is_locked(self) -> bool | None:
        if self.source is None or self.source.state not in tuple(LockState):
            return None
        return self._is(LockState.LOCKED)

    @property
    def is_locking(self) -> bool:
        return self._is(LockState.LOCKING)

    @property
    def is_unlocking(self) -> bool:
        return self._is(LockState.UNLOCKING)

    @property
    def is_jammed(self) -> bool:
        return self._is(LockState.JAMMED)

    @property
    def is_open(self) -> bool:
        return self._is(LockState.OPEN)

    @property
    def is_opening(self) -> bool:
        return self._is(LockState.OPENING)

    async def async_lock(self, **kwargs: Any) -> None:
        await self.async_command(
            "lock",
            _code(kwargs),
            shows=lambda s: s.state in (LockState.LOCKING, LockState.LOCKED),
        )

    async def async_unlock(self, **kwargs: Any) -> None:
        await self.async_command(
            "unlock",
            _code(kwargs),
            shows=lambda s: (
                s.state in (LockState.UNLOCKING, LockState.UNLOCKED, LockState.OPEN)
            ),
        )

    async def async_open(self, **kwargs: Any) -> None:
        await self.async_command(
            "open",
            _code(kwargs),
            shows=lambda s: s.state in (LockState.OPENING, LockState.OPEN),
        )
