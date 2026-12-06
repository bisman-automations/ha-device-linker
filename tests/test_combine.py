"""Pairing the copies of a device's entities, loaded without the package.

``combine.py`` has no Home Assistant imports, like ``matching.py``.
"""

import importlib.util
from pathlib import Path
import sys
import types

_SRC = Path(__file__).resolve().parents[1] / "custom_components" / "device_linker"
_PKG = "device_linker_pure"
if _PKG not in sys.modules:
    _package = types.ModuleType(_PKG)
    _package.__path__ = [str(_SRC)]
    sys.modules[_PKG] = _package


def _load(name: str):
    if f"{_PKG}.{name}" in sys.modules:
        return sys.modules[f"{_PKG}.{name}"]
    spec = importlib.util.spec_from_file_location(f"{_PKG}.{name}", _SRC / f"{name}.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[f"{_PKG}.{name}"] = module
    spec.loader.exec_module(module)
    return module


_load("const")
combine = _load("combine")
Member = combine.Member


def _m(entity_id, device, integration, name=""):
    return Member(entity_id, device, integration, name)


def test_one_of_a_kind_on_each_device_is_one_slot() -> None:
    slots = combine.plan_slots(
        [
            _m("light.lamp_cloud", "c", "cloudy"),
            _m("light.lamp_ble", "b", "switchbot"),
            _m("light.lamp_matter", "a", "matter"),
            _m("sensor.lamp_power", "a", "matter"),
        ],
        ["switchbot", "matter"],
        ["a", "b", "c"],
    )
    assert len(slots) == 1
    assert slots[0].domain == "light"
    assert slots[0].key == ""
    # Preferred integrations first, in their order; the rest by device order.
    assert slots[0].entity_ids == [
        "light.lamp_ble",
        "light.lamp_matter",
        "light.lamp_cloud",
    ]


def test_a_power_strip_pairs_outlets_by_name() -> None:
    slots = combine.plan_slots(
        [
            _m("switch.strip_outlet_1", "a", "matter", "Outlet 1"),
            _m("switch.strip_outlet_2", "a", "matter", "Outlet 2"),
            _m("switch.cloud_1", "b", "cloudy", "outlet 1"),
            _m("switch.cloud_2", "b", "cloudy", "Outlet-2"),
            _m("switch.cloud_usb", "b", "cloudy", "USB"),
        ],
        ["matter"],
        ["a", "b"],
    )
    assert [(s.key, s.entity_ids) for s in slots] == [
        ("outlet 1", ["switch.strip_outlet_1", "switch.cloud_1"]),
        ("outlet 2", ["switch.strip_outlet_2", "switch.cloud_2"]),
    ]


def test_a_kind_on_only_one_device_is_left_alone() -> None:
    slots = combine.plan_slots(
        [
            _m("cover.curtain_matter", "a", "matter"),
            _m("cover.curtain_ble", "b", "switchbot"),
            _m("light.curtain_light", "a", "matter"),
            _m("climate.thermostat", "a", "matter"),
        ],
        [],
        ["a", "b"],
    )
    assert [(s.domain, s.entity_ids) for s in slots] == [
        ("cover", ["cover.curtain_matter", "cover.curtain_ble"])
    ]


def test_the_last_real_change_wins() -> None:
    assert combine.freshest([("a", 10.0), ("b", 30.0), ("c", 20.0)]) == "b"
    # A tie goes to the earlier (preferred) copy.
    assert combine.freshest([("a", 10.0), ("b", 10.0)]) == "a"
    assert combine.freshest([]) is None


def test_combined_name() -> None:
    combined_name = combine.combined_name
    assert combined_name("Bedroom Lamp") == "Bedroom Lamp (Combined)"
    # Never twice, whatever the case.
    assert combined_name("Bedroom Lamp (Combined)") == "Bedroom Lamp (Combined)"
    assert combined_name("Bedroom Lamp (combined) ") == "Bedroom Lamp (Combined)"
    assert combined_name("") == "(Combined)"
