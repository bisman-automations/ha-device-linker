"""Constants for Device Linker."""

import re

MAC_PATTERN = re.compile(
    r"^(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}$"
    r"|^(?:[0-9A-Fa-f]{2}-){5}[0-9A-Fa-f]{2}$"
)

DOMAIN = "device_linker"
# Current group-based configuration.
CONF_MAIN_DEVICE_ID = "main_device_id"
CONF_LINKED_DEVICE_IDS = "linked_device_ids"
CONF_ADDED_CONNECTIONS = "added_connections"
# Legacy keys retained so existing 1.0.0 entries remain usable and editable.
CONF_DEVICE_ID = "device_id"
CONF_PEER_DEVICE_ID = "peer_device_id"
CONF_MAC_ADDRESS = "mac_address"
CONF_SELECTED_MAC_ADDRESS = "selected_mac_address"
CONF_ADDED_CONNECTION = "added_connection"
CONF_TARGET_DEVICES = "target_devices"
# Suggestion preferences. Stored once for the whole integration, not on a
# single link, and edited from every entry's options flow.
CONF_SUGGESTION_THRESHOLD = "suggestion_threshold"
CONF_MATCH_HARDWARE = "match_hardware"
CONF_MATCH_NAMES = "match_names"
# Automatic linking. Stored with the suggestion preferences, for the whole
# integration. Off unless the suggestions store contains this key: a missing
# key follows ``DEFAULT_AUTO_LINK``, and a stored true or false is kept.
# ``origin`` on a config entry is ``manual`` or ``auto``.
CONF_AUTO_LINK = "auto_link"
CONF_AUTO_LINK_THRESHOLD = "auto_link_threshold"
# Kept in the store and in Matching settings. Since 2.13.0 a fuzzy or
# similar name is never linked without confirmation, so this no longer
# writes a link on its own. Added in 2.0.0.
CONF_AUTO_LINK_SIMILAR = "auto_link_similar"
# Also link services: devices marked as services and every device of a
# service integration (Music Assistant players). Off by default.
CONF_INCLUDE_SERVICES = "include_services"
# A link you've confirmed is never unlinked by Device Linker on its own.
CONF_CONFIRMED = "confirmed"
# Integrations trusted to report a device's real MAC address, most trusted
# first. Their address is preferred when a link has a choice.
CONF_PREFERRED_MAC_SOURCES = "preferred_mac_sources"
# Used until the setting is saved: network integrations that see devices by
# their MAC address. Integrations that aren't installed are simply skipped.
DEFAULT_PREFERRED_MAC_SOURCES = (
    "unifi",
    "tplink_omada",
    "fritz",
    "asuswrt",
    "netgear",
    "mikrotik",
    "nmap_tracker",
)
# Settings: match one chip's Wi-Fi and Bluetooth addresses (suggestions only),
# and link same-named devices with no address through a shared ID.
CONF_MATCH_NEARBY_MACS = "match_nearby_macs"
# Integrations whose devices may be in more than one link.
CONF_MULTI_LINK_INTEGRATIONS = "multi_link_integrations"
CONF_SHARED_ID_LINKS = "shared_id_links"
# Devices never suggested or linked automatically (a settings list).
CONF_IGNORED_DEVICES = "ignored_devices"
# On a suggestion: don't link, and add these devices to that list.
CONF_NEVER_SUGGEST = "never_suggest"
CONF_ORIGIN = "origin"
ORIGIN_MANUAL = "manual"
ORIGIN_AUTO = "auto"

# 0.8 keeps a shared distinctive word ("ceiling", "tablet") and drops weak
# partial overlaps. Lower it from the options flow to see more name matches.
DEFAULT_SUGGESTION_THRESHOLD = 0.8
# Off for a new install and for a suggestions store that never saved
# ``auto_link``. An install that saved true or false keeps that choice.
# Turning it on writes a MAC address or a shared ID onto devices that
# belong to other integrations, and only for a hardware match or the same
# multi-word name. Fuzzy names stay suggestions either way.
DEFAULT_AUTO_LINK = False
# Still stored and shown. Since 2.13.0 a fuzzy name is never linked without
# confirmation, so this threshold no longer admits one. Exact names and
# hardware matches do not use it.
DEFAULT_AUTO_LINK_THRESHOLD = 0.95
SUGGESTION_THRESHOLD_MIN = 0.5
SUGGESTION_THRESHOLD_MAX = 1.0
SUGGESTION_THRESHOLD_STEP = 0.05
# One anchor can collect several integrations. Past this, further devices
# stay suggestions so a generic name cannot attach the whole registry.
MAX_AUTO_LINK_GROUP = 10

# Registry updates arrive in bursts (a UniFi poll rewrites many clients).
# Wait briefly so one scan sees the whole burst.
SUGGESTION_DEBOUNCE_SECONDS = 2.0
# The integrations page lists discovered flows. Cap them so a large network
# does not fill the page; the sensor and diagnostics still list the rest.
MAX_DISCOVERY_FLOWS = 10
MAX_LISTED_SUGGESTIONS = 25

# 2.0.0 keeps every link as a subentry of one Device Linker entry, the hub.
# The hub's data is ``{"hub": True}``. An old link entry that migration folded
# into the hub keeps ``{"merged_into": <hub entry id>}`` until it is removed.
CONF_HUB = "hub"
CONF_MERGED_INTO = "merged_into"
HUB_UNIQUE_ID = DOMAIN
HUB_TITLE = "Device Linker"
SUBENTRY_LINK = "link"
# 2.14.0: a combined device for one link. Its own subentry type, so link
# payloads (rebuilt from scratch in several places) never carry it.
SUBENTRY_COMBINE = "combine"
# The link (subentry id) a combined device stands for, and the integrations
# to send commands through, most preferred first.
CONF_LINK_ID = "link_id"
CONF_PREFERRED_INTEGRATIONS = "preferred_integrations"
# Identifier value prefix of a combined device (never "link_", which the
# reconcile removes as a 2.2.0-2.4.0 leftover).
COMBINED_DEVICE_PREFIX = "combined_"
# Entity platforms a combined device stands in for.
COMBINE_DOMAINS = ("light", "switch", "cover", "lock", "fan")
# Entities Device Linker hid because a combined entity stands in for them.
COMBINED_STORAGE_KEY = "device_linker.combined"
COMBINED_STORAGE_VERSION = 1
CONFIG_VERSION = 3
# The links the hub last applied, by subentry id, so a link deleted while
# Device Linker was not running is still undone at the next start.
LINKS_STORAGE_KEY = "device_linker.links"
LINKS_STORAGE_VERSION = 1

DATA_MANAGER = "manager"
SERVICE_RESCAN = "rescan_suggestions"
SERVICE_RESET = "reset_dismissed"
ISSUE_AUTO_LINKED = "auto_linked"
STORAGE_KEY = "device_linker.suggestions"
# Version 1 is still the on-disk shape. 1.3.0 adds keys (``auto_link``,
# ``auto_link_threshold``, ``unlinked``, ``announced``). A missing
# ``auto_link`` loads as ``DEFAULT_AUTO_LINK`` (off since 2.13.0). A stored
# true or false is kept, including an install that saved the old default by
# opening Matching settings or by an earlier scan writing the store. Other
# missing keys load as the defaults below, so a 1.2 store keeps its
# threshold and dismissals.
STORAGE_VERSION = 1

REASON_MAC = "mac"
REASON_IDENTIFIER = "identifier"
REASON_NAME = "name"
# Two addresses one or two apart from one maker: one chip's Wi-Fi and
# Bluetooth addresses (ESP32 uses its Wi-Fi address plus 2 for Bluetooth).
REASON_NEARBY_MAC = "nearby_mac"
