"""Shared setup for the combined-entity platforms."""

from __future__ import annotations

from collections.abc import Callable

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import Entity
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .combine import Slot
from .combined import CombinedPlan, entities_for
from .registry import is_hub


def setup_combined(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
    domain: str,
    factory: Callable[[CombinedPlan, Slot], Entity],
) -> None:
    """Add this platform's combined entities, each under its subentry."""
    if not is_hub(entry):
        return
    for subentry_id, entities in entities_for(hass, entry, domain, factory).items():
        async_add_entities(entities, config_subentry_id=subentry_id)
