"""Combined devices: one device, and one entity per kind, for a link.

A link's devices are one piece of hardware seen through several
integrations. A combined device (its own subentry, type ``combine``) stands
in for them:

- **State** comes from the copy that reported a change last
  (``combine.freshest``), so a cloud copy still showing an old state doesn't
  win over Bluetooth that just saw the change.
- **Commands** go to the preferred integration first. If that copy is
  unavailable, the call fails, or the device doesn't show the change within
  ``CONFIRM_SECONDS``, the next copy is tried. Commands are never mirrored to
  the other copies: it's one device, and a second command could undo the
  first (a toggle) or move a curtain twice.
- **The other copies** are asked to refresh their state after a command, so
  their own entities catch up without commanding the device again.
- **The copies are hidden** while a combined entity stands in for them, so
  dashboards, voice and automations see one. Unhidden again when the combined
  device is removed. A copy someone hid themselves is left alone.
"""

from __future__ import annotations

import asyncio
from collections.abc import Callable, Iterable
import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry, ConfigSubentry
from homeassistant.const import ATTR_ENTITY_ID, STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import (
    CALLBACK_TYPE,
    Event,
    EventStateChangedData,
    HomeAssistant,
    State,
    callback,
)
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import (
    area_registry as ar,
    device_registry as dr,
    entity_registry as er,
)
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity import Entity
from homeassistant.helpers.event import async_track_state_change_event
from homeassistant.helpers.storage import Store

from .combine import Member, Slot, combined_name, freshest, plan_slots
from .const import (
    COMBINE_DOMAINS,
    COMBINED_DEVICE_PREFIX,
    COMBINED_STORAGE_KEY,
    COMBINED_STORAGE_VERSION,
    CONF_LINK_ID,
    CONF_LINKED_DEVICE_IDS,
    CONF_MAC_ADDRESS,
    CONF_MAIN_DEVICE_ID,
    CONF_PREFERRED_INTEGRATIONS,
    DOMAIN,
    SUBENTRY_COMBINE,
)
from .registry import hub_links, is_mac

_LOGGER = logging.getLogger(__name__)

# How long one copy gets to take a command, and to show the change.
COMMAND_TIMEOUT = 10
CONFIRM_SECONDS = 5


def combine_subentries(entry: ConfigEntry) -> dict[str, ConfigSubentry]:
    """Every combined device of the hub, by subentry id."""
    return {
        subentry_id: subentry
        for subentry_id, subentry in entry.subentries.items()
        if subentry.subentry_type == SUBENTRY_COMBINE
    }


def link_device_ids(settings: dict[str, Any]) -> list[str]:
    """A link's devices, the main device first."""
    ids: list[str] = []
    main = settings.get(CONF_MAIN_DEVICE_ID)
    if isinstance(main, str):
        ids.append(main)
    ids += [
        d
        for d in settings.get(CONF_LINKED_DEVICE_IDS) or []
        if isinstance(d, str) and d not in ids
    ]
    return ids


def link_integrations(hass: HomeAssistant, device_ids: Iterable[str]) -> list[str]:
    """The integrations (domains) of a link's devices, in device order."""
    registry = dr.async_get(hass)
    domains: list[str] = []
    for device_id in device_ids:
        device = registry.async_get(device_id)
        if device is None or device.config_entry_id is None:
            continue
        entry = hass.config_entries.async_get_entry(device.config_entry_id)
        if entry is not None and entry.domain not in domains:
            domains.append(entry.domain)
    return domains


def link_members(hass: HomeAssistant, device_ids: Iterable[str]) -> list[Member]:
    """Every entity on the link's devices that a combined entity could use.

    Enabled entities of the kinds we combine, not configuration or diagnostic
    entities, and never one of Device Linker's own.
    """
    entities = er.async_get(hass)
    members: list[Member] = []
    for device_id in device_ids:
        for entry in er.async_entries_for_device(entities, device_id):
            if (
                entry.domain not in COMBINE_DOMAINS
                or entry.platform == DOMAIN
                or entry.entity_category is not None
                or entry.disabled_by is not None
            ):
                continue
            members.append(
                Member(
                    entity_id=entry.entity_id,
                    device_id=device_id,
                    integration=entry.platform,
                    name=entry.original_name or "",
                )
            )
    return members


class CombinedPlan:
    """What one combined device stands in for."""

    def __init__(
        self,
        subentry_id: str,
        link_id: str,
        device_ids: list[str],
        slots: list[Slot],
        device_info: DeviceInfo,
        command_integrations: list[str] | None = None,
        name: str = "",
    ) -> None:
        self.subentry_id = subentry_id
        # Integrations commands may go through; empty: every one.
        self.command_integrations = command_integrations or []
        self.link_id = link_id
        self.device_ids = device_ids
        self.slots = slots
        self.device_info = device_info
        # The combined device's name: "<device name> (Combined)". Kept apart
        # from the device info, which is a dataclass from Home Assistant
        # 2026.11 and a dict before; reading it like a dict is deprecated.
        self.name = name

    @property
    def entity_ids(self) -> set[str]:
        return {e for slot in self.slots for e in slot.entity_ids}


def plan_combined(
    hass: HomeAssistant, hub: ConfigEntry, subentry: ConfigSubentry
) -> CombinedPlan | None:
    """The plan for one combined device, or None when its link is gone."""
    link_id = subentry.data.get(CONF_LINK_ID)
    settings = hub_links(hub).get(link_id) if isinstance(link_id, str) else None
    if settings is None:
        return None
    device_ids = link_device_ids(settings)
    chosen = [d for d in subentry.data.get(CONF_PREFERRED_INTEGRATIONS) or [] if d]
    preferred = chosen or link_integrations(hass, device_ids)
    slots = plan_slots(link_members(hass, device_ids), preferred, device_ids)
    source = _source_device(hass, slots, device_ids)
    return CombinedPlan(
        subentry.subentry_id,
        link_id,
        device_ids,
        slots,
        _device_info(hass, subentry, settings, source),
        chosen,
        name=_device_name(subentry, source),
    )


def _source_device(
    hass: HomeAssistant, slots: list[Slot], device_ids: list[str]
) -> dr.DeviceEntry | None:
    """The preferred copy's device, which the combined device is named after."""
    first = next(
        (m.device_id for slot in slots for m in slot.members[:1]),
        device_ids[0] if device_ids else None,
    )
    return dr.async_get(hass).async_get(first) if first else None


def _device_name(subentry: ConfigSubentry, source: dr.DeviceEntry | None) -> str:
    """The combined device's name: "<device name> (Combined)"."""
    return combined_name(
        (source.name_by_user or source.name or "") if source else subentry.title
    )


def _device_info(
    hass: HomeAssistant,
    subentry: ConfigSubentry,
    settings: dict[str, Any],
    source: dr.DeviceEntry | None,
) -> DeviceInfo:
    """Our device, named and described after the preferred copy's device.

    It carries the link's MAC (or shared ID), so Home Assistant shows it
    with the others under Linked devices.
    """
    value = str(settings.get(CONF_MAC_ADDRESS) or "")
    identifiers = {(DOMAIN, f"{COMBINED_DEVICE_PREFIX}{subentry.subentry_id}")}
    connections: set[tuple[str, str]] = set()
    if value and is_mac(value):
        connections.add((dr.CONNECTION_NETWORK_MAC, value))
    elif value:
        identifiers.add((DOMAIN, value))
    suggested_area = None
    if source is not None and source.area_id:
        area = ar.async_get(hass).async_get_area(source.area_id)
        if area is not None:
            suggested_area = area.name
    # Built whole with keyword arguments: DeviceInfo is a dataclass from Home
    # Assistant 2026.11, and setting its keys like a dict is deprecated.
    extra: dict[str, Any] = {}
    if connections:
        extra["connections"] = connections
    if suggested_area is not None:
        extra["suggested_area"] = suggested_area
    return DeviceInfo(
        identifiers=identifiers,
        name=_device_name(subentry, source),
        manufacturer=source.manufacturer if source else None,
        model=source.model if source else None,
        **extra,
    )


def async_plans(hass: HomeAssistant, hub: ConfigEntry) -> list[CombinedPlan]:
    """Every combined device's plan (links that are gone are skipped)."""
    plans: list[CombinedPlan] = []
    for subentry in combine_subentries(hub).values():
        if (plan := plan_combined(hass, hub, subentry)) is not None:
            plans.append(plan)
    return plans


def combined_signature(hub: ConfigEntry) -> tuple:
    """What the combined devices depend on: their settings and their links'
    devices. A change means the combined entities are set up again."""
    links = hub_links(hub)
    parts = []
    for subentry_id, subentry in sorted(combine_subentries(hub).items()):
        link_id = subentry.data.get(CONF_LINK_ID)
        settings = links.get(link_id) if isinstance(link_id, str) else None
        parts.append(
            (
                subentry_id,
                link_id,
                tuple(subentry.data.get(CONF_PREFERRED_INTEGRATIONS) or ()),
                tuple(link_device_ids(settings)) if settings else None,
                str(settings.get(CONF_MAC_ADDRESS)) if settings else None,
            )
        )
    return tuple(parts)


async def async_sync_hidden(hass: HomeAssistant, plans: list[CombinedPlan]) -> None:
    """Hide the copies combined entities stand in for; unhide the ones that
    no longer are. Only copies Device Linker hid are ever unhidden."""
    store: Store[dict[str, Any]] = Store(
        hass, COMBINED_STORAGE_VERSION, COMBINED_STORAGE_KEY
    )
    stored = await store.async_load() or {}
    hidden = {e for e in stored.get("hidden", []) if isinstance(e, str)}
    wanted = {e for plan in plans for e in plan.entity_ids}
    registry = er.async_get(hass)
    for entity_id in sorted(wanted - hidden):
        entry = registry.async_get(entity_id)
        if entry is not None and entry.hidden_by is None:
            registry.async_update_entity(
                entity_id, hidden_by=er.RegistryEntryHider.INTEGRATION
            )
            hidden.add(entity_id)
    for entity_id in sorted(hidden - wanted):
        entry = registry.async_get(entity_id)
        if entry is not None and entry.hidden_by is er.RegistryEntryHider.INTEGRATION:
            registry.async_update_entity(entity_id, hidden_by=None)
        hidden.discard(entity_id)
    if hidden != set(stored.get("hidden", [])):
        await store.async_save({"hidden": sorted(hidden)})


async def async_unhide_all(hass: HomeAssistant) -> None:
    """Put back every copy Device Linker hid (the hub is being removed)."""
    await async_sync_hidden(hass, [])
    await Store(hass, COMBINED_STORAGE_VERSION, COMBINED_STORAGE_KEY).async_remove()


def _usable(state: State | None) -> bool:
    return state is not None and state.state != STATE_UNAVAILABLE


class CombinedEntity(Entity):
    """One entity standing in for the same entity in several integrations."""

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, plan: CombinedPlan, slot: Slot) -> None:
        self._slot = slot
        # Every copy is read for the state; commands go only through the
        # integrations picked (all of them when none were), in order.
        self._watched = slot.entity_ids
        allowed = set(plan.command_integrations)
        self._order = [
            m.entity_id for m in slot.members if not allowed or m.integration in allowed
        ] or self._watched
        self._attr_unique_id = f"{plan.subentry_id}_{slot.domain}_{slot.key or 'main'}"
        self._attr_device_info = plan.device_info
        # The device's main light (or lock...) takes the device's name; an
        # outlet among several keeps its own ("Outlet 1").
        self._attr_name = slot.members[0].name if slot.key else None
        self._source: State | None = None

    @property
    def source(self) -> State | None:
        """The copy whose state this entity shows right now."""
        return self._source

    @property
    def available(self) -> bool:
        return self._source is not None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {
            "entities": list(self._watched),
            "showing": self._source.entity_id if self._source else None,
        }

    def attr(self, name: str, default: Any = None) -> Any:
        """An attribute of the copy being shown."""
        if self._source is None:
            return default
        return self._source.attributes.get(name, default)

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(
            async_track_state_change_event(self.hass, self._watched, self._changed)
        )
        self._pick_source()

    @callback
    def _changed(self, _event: Event[EventStateChangedData]) -> None:
        self._pick_source()
        self.async_write_ha_state()

    @callback
    def _pick_source(self) -> None:
        """The copy that last reported a real change, of those available.

        Unknown only counts when no copy knows its state.
        """
        states = [self.hass.states.get(e) for e in self._watched]
        usable = [s for s in states if _usable(s)]
        known = [s for s in usable if s.state != STATE_UNKNOWN]
        pick = freshest((s.entity_id, s.last_updated_timestamp) for s in known)
        if pick is None and usable:
            pick = usable[0].entity_id
        self._source = next((s for s in usable if s.entity_id == pick), None)

    async def async_command(
        self,
        service: str,
        data: dict[str, Any] | None = None,
        *,
        shows: Callable[[State], bool] | None = None,
    ) -> None:
        """Send a command through the preferred copy, then the next ones.

        ``shows`` says whether a copy's state shows the command worked; the
        next copy is tried when it doesn't within ``CONFIRM_SECONDS``.
        Without it, the first copy that takes the command is enough.
        """
        domain = self._slot.domain
        tried: list[str] = []
        problem: str | None = None
        for entity_id in self._order:
            if not _usable(self.hass.states.get(entity_id)):
                continue
            tried.append(entity_id)
            try:
                async with asyncio.timeout(COMMAND_TIMEOUT):
                    await self.hass.services.async_call(
                        domain,
                        service,
                        {**(data or {}), ATTR_ENTITY_ID: entity_id},
                        blocking=True,
                        context=self._context,
                    )
            except (HomeAssistantError, TimeoutError) as err:
                problem = str(err) or type(err).__name__
                _LOGGER.debug("%s couldn't %s: %s", entity_id, service, problem)
                continue
            if shows is None or await self._async_shows(entity_id, shows):
                self._refresh_others(entity_id)
                return
            problem = "the device didn't change"
            _LOGGER.debug(
                "%s took %s but didn't change; trying the next one", entity_id, service
            )
        if not tried:
            raise HomeAssistantError(f"No copy of {self.entity_id} is available")
        raise HomeAssistantError(
            f"{self.entity_id} couldn't {service.replace('_', ' ')} "
            f"through {', '.join(tried)}: {problem}"
        )

    async def _async_shows(
        self, entity_id: str, shows: Callable[[State], bool]
    ) -> bool:
        """Wait up to CONFIRM_SECONDS for the copy to show the change."""
        state = self.hass.states.get(entity_id)
        if state is not None and shows(state):
            return True
        done = asyncio.Event()

        @callback
        def _check(event: Event[EventStateChangedData]) -> None:
            new = event.data["new_state"]
            if new is not None and shows(new):
                done.set()

        unsub: CALLBACK_TYPE = async_track_state_change_event(
            self.hass, [entity_id], _check
        )
        try:
            async with asyncio.timeout(CONFIRM_SECONDS):
                await done.wait()
            return True
        except TimeoutError:
            return False
        finally:
            unsub()

    @callback
    def _refresh_others(self, used: str) -> None:
        """Ask the other copies to read the device again, without commanding it."""
        others = [
            e for e in self._watched if e != used and _usable(self.hass.states.get(e))
        ]
        if not others or not self.hass.services.has_service(
            "homeassistant", "update_entity"
        ):
            return

        async def _refresh() -> None:
            try:
                await self.hass.services.async_call(
                    "homeassistant",
                    "update_entity",
                    {ATTR_ENTITY_ID: others},
                    blocking=True,
                )
            except HomeAssistantError as err:
                _LOGGER.debug("Couldn't refresh %s: %s", others, err)

        self.hass.async_create_background_task(
            _refresh(), f"device_linker refresh {self.entity_id}"
        )


def entities_for(
    hass: HomeAssistant,
    hub: ConfigEntry,
    domain: str,
    factory: Callable[[CombinedPlan, Slot], Entity],
) -> dict[str, list[Entity]]:
    """This platform's combined entities, by combined-device subentry id."""
    found: dict[str, list[Entity]] = {}
    for plan in async_plans(hass, hub):
        entities = [factory(plan, slot) for slot in plan.slots if slot.domain == domain]
        if entities:
            found[plan.subentry_id] = entities
    return found
