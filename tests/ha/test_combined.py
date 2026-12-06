"""Combined devices: one device and one entity for a link's copies."""

from __future__ import annotations

from datetime import timedelta
from unittest.mock import patch

import pytest
from pytest_homeassistant_custom_component.common import (
    async_fire_time_changed,
    async_mock_service,
)

from custom_components.device_linker import COMBINED_RESCAN_DELAY
from custom_components.device_linker.const import (
    CONF_LINK_ID,
    CONF_PREFERRED_INTEGRATIONS,
    DOMAIN,
    SUBENTRY_COMBINE,
)
from homeassistant.config_entries import SOURCE_RECONFIGURE, SOURCE_USER
from homeassistant.const import EVENT_CALL_SERVICE
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.util import dt as dt_util
from tests.ha.helpers import links, remove_link
from tests.ha.test_config_flow import _devices, _setup_hub
from tests.ha.test_multi_link import _link
from tests.ha.test_suggestions import _disable_auto_link

MAC = "aa:bb:cc:00:00:01"
MATTER = "light.lamp_matter"
BLE = "light.lamp_ble"
CLOUD = "light.lamp_cloud"
LIGHT_ATTRS = {"supported_color_modes": ["brightness"], "color_mode": "brightness"}


def _entity(hass, device, domain, platform, object_id, name=None):
    entry = er.async_get(hass).async_get_or_create(
        domain,
        platform,
        object_id,
        device_id=device.id,
        suggested_object_id=object_id,
        original_name=name,
    )
    return entry.entity_id


class Copies:
    """Pretend integrations: record each command, and change the copy's state
    unless it's set to ignore commands."""

    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass
        self.calls: list[tuple[str, str, dict]] = []
        self.dead: set[str] = set()
        hass.bus.async_listen(EVENT_CALL_SERVICE, self._call)

    @callback
    def _call(self, event: Event) -> None:
        data = dict(event.data.get("service_data") or {})
        entity_id = data.pop("entity_id", None)
        if not isinstance(entity_id, str) or not entity_id.startswith(
            ("light.lamp_", "switch.strip_")
        ):
            return
        service = event.data["service"]
        self.calls.append((entity_id, service, data))
        if entity_id in self.dead:
            return
        old = self.hass.states.get(entity_id)
        attrs = dict(old.attributes) if old else {}
        attrs.update({k: v for k, v in data.items() if k == "brightness"})
        self.hass.states.async_set(
            entity_id, "on" if service == "turn_on" else "off", attrs
        )

    def to(self, entity_id: str) -> list[str]:
        return [service for e, service, _ in self.calls if e == entity_id]


def _places(order, total=3) -> dict[str, str]:
    """The order form's answer: one integration (or "skip") per place."""
    picked = list(order) + ["skip"] * (total - len(order))
    return {f"order_{n}": value for n, value in enumerate(picked, start=1)}


async def _lamp(hass, *, preferred=("switchbot", "matter", "cloudy")):
    hub = await _setup_hub(hass)
    await _disable_auto_link(hass)
    matter, ble, cloud = _devices(
        hass,
        ("matter", "Bedroom Lamp", MAC.upper()),
        ("switchbot", "Bedroom Lamp BLE", None),
        ("cloudy", "Bedroom Lamp Cloud", None),
    )
    _entity(hass, matter, "light", "matter", "lamp_matter")
    _entity(hass, ble, "light", "switchbot", "lamp_ble")
    _entity(hass, cloud, "light", "cloudy", "lamp_cloud")
    for entity_id in (MATTER, BLE, CLOUD):
        hass.states.async_set(entity_id, "off", LIGHT_ATTRS)
    await _link(hass, hub, matter, [ble, cloud], MAC)
    link = links(hass)[0]
    result = await hass.config_entries.subentries.async_init(
        (hub.entry_id, SUBENTRY_COMBINE), context={"source": SOURCE_USER}
    )
    assert result["step_id"] == "user"
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"], {CONF_LINK_ID: link.entry_id}
    )
    assert result["step_id"] == "order"
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"], _places(preferred)
    )
    assert result["type"] == "create_entry"
    assert result["title"] == "Bedroom Lamp (Combined)"
    await hass.async_block_till_done(wait_background_tasks=True)
    return hub, link


def _combined(hass, domain="light") -> list[er.RegistryEntry]:
    return [
        e
        for e in er.async_get(hass).entities.values()
        if e.platform == DOMAIN and e.domain == domain
    ]


async def test_a_combined_light_stands_in_for_the_copies(hass) -> None:
    hub, _link_ = await _lamp(hass)
    [light] = _combined(hass)
    registry = er.async_get(hass)
    # One device of ours, linked to the others by the link's MAC.
    device = dr.async_get(hass).async_get(light.device_id)
    assert (dr.CONNECTION_NETWORK_MAC, MAC) in device.connections
    assert device.name == "Bedroom Lamp BLE (Combined)"  # after the preferred copy
    assert light.config_subentry_id is not None
    # The copies are hidden.
    for entity_id in (MATTER, BLE, CLOUD):
        assert (
            registry.async_get(entity_id).hidden_by is er.RegistryEntryHider.INTEGRATION
        )
    state = hass.states.get(light.entity_id)
    assert state.state == "off"
    assert state.attributes["entities"] == [BLE, MATTER, CLOUD]


async def test_commands_go_through_the_preferred_copy_only(hass) -> None:
    await _lamp(hass)
    copies = Copies(hass)
    refresh = async_mock_service(hass, "homeassistant", "update_entity")
    [light] = _combined(hass)
    await hass.services.async_call(
        "light",
        "turn_on",
        {"entity_id": light.entity_id, "brightness": 128},
        blocking=True,
    )
    await hass.async_block_till_done(wait_background_tasks=True)
    assert copies.calls == [(BLE, "turn_on", {"brightness": 128})]
    assert hass.states.get(light.entity_id).state == "on"
    assert hass.states.get(light.entity_id).attributes["brightness"] == 128
    # The others are asked to read the device again, not commanded.
    assert refresh[0].data["entity_id"] == [MATTER, CLOUD]


async def test_an_unavailable_copy_is_skipped(hass) -> None:
    await _lamp(hass)
    copies = Copies(hass)
    hass.states.async_set(BLE, "unavailable")
    [light] = _combined(hass)
    await hass.services.async_call(
        "light", "turn_on", {"entity_id": light.entity_id}, blocking=True
    )
    assert copies.to(BLE) == []
    assert copies.to(MATTER) == ["turn_on"]
    assert copies.to(CLOUD) == []


async def test_a_copy_that_doesnt_change_hands_over_to_the_next(hass) -> None:
    await _lamp(hass)
    copies = Copies(hass)
    copies.dead.add(BLE)
    [light] = _combined(hass)
    with patch("custom_components.device_linker.combined.CONFIRM_SECONDS", 0.05):
        await hass.services.async_call(
            "light", "turn_on", {"entity_id": light.entity_id}, blocking=True
        )
    assert [e for e, _s, _d in copies.calls] == [BLE, MATTER]
    assert hass.states.get(light.entity_id).state == "on"


async def test_nothing_working_is_an_error(hass) -> None:
    await _lamp(hass)
    copies = Copies(hass)
    copies.dead |= {BLE, MATTER, CLOUD}
    [light] = _combined(hass)
    with (
        patch("custom_components.device_linker.combined.CONFIRM_SECONDS", 0.05),
        pytest.raises(HomeAssistantError, match="didn't change"),
    ):
        await hass.services.async_call(
            "light", "turn_on", {"entity_id": light.entity_id}, blocking=True
        )
    assert [e for e, _s, _d in copies.calls] == [BLE, MATTER, CLOUD]


async def test_an_unpicked_integration_is_never_commanded(hass) -> None:
    await _lamp(hass, preferred=("matter",))
    copies = Copies(hass)
    copies.dead.add(MATTER)
    [light] = _combined(hass)
    with (
        patch("custom_components.device_linker.combined.CONFIRM_SECONDS", 0.05),
        pytest.raises(HomeAssistantError),
    ):
        await hass.services.async_call(
            "light", "turn_on", {"entity_id": light.entity_id}, blocking=True
        )
    assert [e for e, _s, _d in copies.calls] == [MATTER]
    # Still read for the state.
    hass.states.async_set(CLOUD, "on", LIGHT_ATTRS)
    await hass.async_block_till_done()
    assert hass.states.get(light.entity_id).state == "on"


async def test_the_copy_that_saw_the_last_change_is_shown(hass) -> None:
    await _lamp(hass)
    [light] = _combined(hass)
    hass.states.async_set(CLOUD, "on", LIGHT_ATTRS)
    await hass.async_block_till_done()
    assert hass.states.get(light.entity_id).state == "on"
    hass.states.async_set(BLE, "off", {**LIGHT_ATTRS, "brightness": 1})
    await hass.async_block_till_done()
    assert hass.states.get(light.entity_id).state == "off"
    # The cloud polls and writes its stale "on" again: not a change.
    hass.states.async_set(CLOUD, "on", LIGHT_ATTRS)
    await hass.async_block_till_done()
    assert hass.states.get(light.entity_id).state == "off"
    assert hass.states.get(light.entity_id).attributes["showing"] == BLE
    # Every copy gone: unavailable.
    for entity_id in (MATTER, BLE, CLOUD):
        hass.states.async_set(entity_id, "unavailable")
    await hass.async_block_till_done()
    assert hass.states.get(light.entity_id).state == "unavailable"


async def test_removing_the_combined_device_unhides_the_copies(hass) -> None:
    hub, _link_ = await _lamp(hass)
    registry = er.async_get(hass)
    # One copy someone hid themselves stays hidden.
    registry.async_update_entity(CLOUD, hidden_by=er.RegistryEntryHider.USER)
    [combined_id] = [
        s for s, sub in hub.subentries.items() if sub.subentry_type == SUBENTRY_COMBINE
    ]
    assert hass.config_entries.async_remove_subentry(hub, combined_id)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert _combined(hass) == []
    assert registry.async_get(MATTER).hidden_by is None
    assert registry.async_get(BLE).hidden_by is None
    assert registry.async_get(CLOUD).hidden_by is er.RegistryEntryHider.USER


async def test_deleting_the_link_removes_its_combined_device(hass) -> None:
    hub, link = await _lamp(hass)
    await remove_link(hass, link)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert not [
        s for s in hub.subentries.values() if s.subentry_type == SUBENTRY_COMBINE
    ]
    assert _combined(hass) == []
    assert er.async_get(hass).async_get(BLE).hidden_by is None


async def test_changing_the_order(hass) -> None:
    hub, _link_ = await _lamp(hass)
    [combined_id] = [
        s for s, sub in hub.subentries.items() if sub.subentry_type == SUBENTRY_COMBINE
    ]
    result = await hass.config_entries.subentries.async_init(
        (hub.entry_id, SUBENTRY_COMBINE),
        context={"source": SOURCE_RECONFIGURE, "subentry_id": combined_id},
    )
    assert result["step_id"] == "reconfigure"
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"], _places(["cloudy", "matter"])
    )
    assert result["reason"] == "reconfigure_successful"
    await hass.async_block_till_done(wait_background_tasks=True)
    [light] = _combined(hass)
    copies = Copies(hass)
    await hass.services.async_call(
        "light", "turn_on", {"entity_id": light.entity_id}, blocking=True
    )
    assert [e for e, _s, _d in copies.calls] == [CLOUD]


async def test_a_power_strip_gets_one_switch_per_outlet(hass) -> None:
    hub = await _setup_hub(hass)
    await _disable_auto_link(hass)
    strip, cloud = _devices(
        hass,
        ("matter", "Power Strip", MAC.upper()),
        ("cloudy", "Power Strip Cloud", None),
    )
    for n in (1, 2):
        _entity(hass, strip, "switch", "matter", f"strip_{n}", f"Outlet {n}")
        _entity(hass, cloud, "switch", "cloudy", f"strip_cloud_{n}", f"Outlet {n}")
        hass.states.async_set(f"switch.strip_{n}", "off")
        hass.states.async_set(f"switch.strip_cloud_{n}", "off")
    await _link(hass, hub, strip, [cloud], MAC)
    result = await hass.config_entries.subentries.async_init(
        (hub.entry_id, SUBENTRY_COMBINE), context={"source": SOURCE_USER}
    )
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"], {CONF_LINK_ID: links(hass)[0].entry_id}
    )
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"], _places(["matter", "cloudy"], total=2)
    )
    await hass.async_block_till_done(wait_background_tasks=True)
    switches = sorted(_combined(hass, "switch"), key=lambda e: e.original_name)
    assert [e.original_name for e in switches] == ["Outlet 1", "Outlet 2"]
    copies = Copies(hass)
    await hass.services.async_call(
        "switch", "turn_on", {"entity_id": switches[1].entity_id}, blocking=True
    )
    assert [e for e, _s, _d in copies.calls] == ["switch.strip_2"]


async def test_nothing_to_combine_without_links(hass) -> None:
    hub = await _setup_hub(hass)
    result = await hass.config_entries.subentries.async_init(
        (hub.entry_id, SUBENTRY_COMBINE), context={"source": SOURCE_USER}
    )
    assert result["reason"] == "no_links_to_combine"


async def test_a_light_added_later_sets_the_combined_device_up_again(hass) -> None:
    """An integration that loads late adds a light to one of the copies'
    devices: the combined device is set up again to pick it up."""
    hub, _link_ = await _lamp(hass)
    cloud_device = er.async_get(hass).async_get(CLOUD).device_id
    with patch.object(hass.config_entries, "async_schedule_reload") as reload:
        er.async_get(hass).async_get_or_create(
            "light", "cloudy", "lamp_cloud_night", device_id=cloud_device
        )
        await hass.async_block_till_done()
        async_fire_time_changed(
            hass, dt_util.utcnow() + timedelta(seconds=COMBINED_RESCAN_DELAY + 1)
        )
        await hass.async_block_till_done()
    reload.assert_called_once_with(hub.entry_id)


async def test_combined_device_uses_no_deprecated_device_info(
    hass, caplog: pytest.LogCaptureFixture
) -> None:
    """Device infos are dataclasses from Home Assistant 2026.11: the combined
    device's is built whole, never changed like a dict."""
    await _lamp(hass)
    assert "Detected that custom integration 'device_linker'" not in caplog.text


async def test_combined_device_is_named_after_the_device(hass) -> None:
    """The device, its main entity and its entry read "<name> (Combined)"."""
    hub, _link_ = await _lamp(hass, preferred=("matter", "switchbot", "cloudy"))
    [light] = _combined(hass)
    device = dr.async_get(hass).async_get(light.device_id)
    assert device.name == "Bedroom Lamp (Combined)"
    assert hass.states.get(light.entity_id).name == "Bedroom Lamp (Combined)"
    [combined] = [
        sub for sub in hub.subentries.values() if sub.subentry_type == SUBENTRY_COMBINE
    ]
    assert combined.title == "Bedroom Lamp (Combined)"


async def test_old_lowercase_titles_are_renamed(hass) -> None:
    hub, _link_ = await _lamp(hass, preferred=("matter", "switchbot", "cloudy"))
    [combined] = [
        sub for sub in hub.subentries.values() if sub.subentry_type == SUBENTRY_COMBINE
    ]
    hass.config_entries.async_update_subentry(
        hub, combined, title="Bedroom Lamp (combined)"
    )
    await hass.async_block_till_done(wait_background_tasks=True)
    assert hub.subentries[combined.subentry_id].title == "Bedroom Lamp (Combined)"


async def _reconfigure(hass, hub):
    [combined_id] = [
        s for s, sub in hub.subentries.items() if sub.subentry_type == SUBENTRY_COMBINE
    ]
    return await hass.config_entries.subentries.async_init(
        (hub.entry_id, SUBENTRY_COMBINE),
        context={"source": SOURCE_RECONFIGURE, "subentry_id": combined_id},
    )


def _defaults(result) -> dict[str, str]:
    return {str(key): key.default() for key in result["data_schema"].schema}


async def test_the_order_form_shows_each_place(hass) -> None:
    """One dropdown per place, filled with the saved order, then Don't use."""
    hub, _link_ = await _lamp(hass, preferred=("cloudy", "matter"))
    result = await _reconfigure(hass, hub)
    assert _defaults(result) == {
        "order_1": "cloudy",
        "order_2": "matter",
        "order_3": "skip",
    }
    # Moving an integration up is picking it in an earlier place.
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"], _places(["matter", "switchbot", "cloudy"])
    )
    assert result["reason"] == "reconfigure_successful"
    [combined] = [
        sub for sub in hub.subentries.values() if sub.subentry_type == SUBENTRY_COMBINE
    ]
    assert combined.data[CONF_PREFERRED_INTEGRATIONS] == [
        "matter",
        "switchbot",
        "cloudy",
    ]


async def test_the_order_form_refuses_twice_and_none(hass) -> None:
    hub, _link_ = await _lamp(hass)
    result = await _reconfigure(hass, hub)
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"], _places(["matter", "matter"])
    )
    assert result["errors"] == {"base": "order_twice"}
    # What was picked stays on the form.
    assert _defaults(result)["order_2"] == "matter"
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"], _places([])
    )
    assert result["errors"] == {"base": "order_none"}
