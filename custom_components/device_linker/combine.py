"""Which entities a combined device stands in for. No Home Assistant imports.

The devices in a link are one piece of hardware seen through several
integrations (Matter, Bluetooth, a cloud). For each kind of entity (light,
switch, cover, lock, fan) the copies are paired into a *slot*: one combined
entity per slot. A device with one entity of a kind pairs with the other
devices' one entity of that kind; a device with several (a power strip's
outlets) pairs them by their own name ("Outlet 1"). Only slots with copies
from two or more devices are combined; anything else is left as it is.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
import re

from .const import COMBINE_DOMAINS


@dataclass(frozen=True)
class Member:
    """One copy of an entity, on one of the link's devices."""

    entity_id: str
    device_id: str
    integration: str
    # The entity's own name, without the device's ("Outlet 1"), or "" when it
    # is the device's main entity.
    name: str = ""

    @property
    def domain(self) -> str:
        return self.entity_id.split(".", 1)[0]


@dataclass(frozen=True)
class Slot:
    """One combined entity: its kind, its name key, and its copies in the
    order commands try them."""

    domain: str
    key: str
    members: tuple[Member, ...] = field(default_factory=tuple)

    @property
    def entity_ids(self) -> list[str]:
        return [m.entity_id for m in self.members]


COMBINED_SUFFIX = " (Combined)"
_COMBINED_SUFFIX = re.compile(r"\s*\(combined\)\s*$", re.IGNORECASE)


def combined_name(name: str) -> str:
    """ "Bedroom Lamp" -> "Bedroom Lamp (Combined)", never twice."""
    base = _COMBINED_SUFFIX.sub("", name or "").strip()
    return f"{base}{COMBINED_SUFFIX}" if base else COMBINED_SUFFIX.strip()


def name_key(name: str | None) -> str:
    """Compare entity names loosely: case, spaces and punctuation ignored."""
    return re.sub(r"[^a-z0-9]+", " ", (name or "").casefold()).strip()


def order_members(
    members: Iterable[Member],
    preferred: Sequence[str],
    device_order: Sequence[str],
) -> tuple[Member, ...]:
    """Preferred integrations first, in their order; then the rest in the
    link's device order (main device first)."""
    rank = {domain: index for index, domain in enumerate(preferred)}
    devices = {device_id: index for index, device_id in enumerate(device_order)}

    def sort_key(member: Member) -> tuple[int, int, str]:
        return (
            rank.get(member.integration, len(rank)),
            devices.get(member.device_id, len(devices)),
            member.entity_id,
        )

    return tuple(sorted(members, key=sort_key))


def plan_slots(
    members: Iterable[Member],
    preferred: Sequence[str],
    device_order: Sequence[str],
) -> list[Slot]:
    """Pair each kind's copies across the link's devices."""
    by_domain: dict[str, dict[str, list[Member]]] = {}
    for member in members:
        if member.domain not in COMBINE_DOMAINS:
            continue
        by_domain.setdefault(member.domain, {}).setdefault(member.device_id, []).append(
            member
        )

    slots: list[Slot] = []
    for domain in COMBINE_DOMAINS:
        per_device = by_domain.get(domain)
        if not per_device or len(per_device) < 2:
            continue
        if all(len(copies) == 1 for copies in per_device.values()):
            # One of this kind on each device: they're the same thing.
            only = [copies[0] for copies in per_device.values()]
            slots.append(Slot(domain, "", order_members(only, preferred, device_order)))
            continue
        # Several on a device: pair by name, one per device.
        by_key: dict[str, dict[str, Member]] = {}
        for device_id, copies in per_device.items():
            for member in copies:
                by_key.setdefault(name_key(member.name), {}).setdefault(
                    device_id, member
                )
        for key in sorted(by_key):
            copies_by_device = by_key[key]
            if len(copies_by_device) < 2:
                continue
            slots.append(
                Slot(
                    domain,
                    key,
                    order_members(copies_by_device.values(), preferred, device_order),
                )
            )
    return slots


def freshest(
    candidates: Iterable[tuple[str, float]],
) -> str | None:
    """The entity whose state changed most recently, from (entity id,
    last updated timestamp) pairs of available copies.

    A cloud integration that polls rewrites the same, possibly stale,
    state; that doesn't move its last-updated time, so the copy that last
    reported a real change wins.
    """
    best: tuple[float, str] | None = None
    for entity_id, updated in candidates:
        if best is None or updated > best[0]:
            best = (updated, entity_id)
    return best[1] if best else None
