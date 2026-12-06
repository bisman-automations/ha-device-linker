<p align="center">
  <img src="https://raw.githubusercontent.com/bisman-automations/ha-device-linker/main/custom_components/device_linker/brand/icon.png" alt="Device Linker icon" width="128">
</p>

# Device Linker

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://hacs.xyz/)
[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-2026.8%2B-blue.svg)](https://www.home-assistant.io/)
[![GitHub Release](https://img.shields.io/github/v/release/bisman-automations/ha-device-linker)](https://github.com/bisman-automations/ha-device-linker/releases)
[![Test](https://github.com/bisman-automations/ha-device-linker/actions/workflows/test.yml/badge.svg)](https://github.com/bisman-automations/ha-device-linker/actions/workflows/test.yml)
[![Validate](https://github.com/bisman-automations/ha-device-linker/actions/workflows/validate.yml/badge.svg)](https://github.com/bisman-automations/ha-device-linker/actions/workflows/validate.yml)
[![License](https://img.shields.io/github/license/bisman-automations/ha-device-linker)](LICENSE)

Device Linker adds a shared MAC address connection (or, when the devices have no MAC in common, another shared ID such as a serial number or VIN) to devices that are already in Home Assistant, so Home Assistant can show them together under **Linked devices**. It links registry entries. On its own it doesn't merge devices or copy their entities; for a link that is one device seen through several integrations, you can add a [combined device](#combined-devices) that does.

One device is the main device: the one that already has the MAC address, or a MAC you type in. Every other device you pick gets that same MAC address, and Home Assistant treats the shared connection as a link.

## Requirements

- Home Assistant 2026.8 or newer.
- The main device and each linked device must already be registered, and they must belong to different config entries. Home Assistant allows a connection on only one device inside a single config entry.

## Installation

Requires **Home Assistant 2026.8 or newer**.

### Marketplace (Home Assistant 2026.11 and newer, recommended)

[![Open your Home Assistant instance and open this repository in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=bisman-automations&repository=ha-device-linker&category=integration)

1. Open the Marketplace and search for **Device Linker**, or select the button above to open this repository in the Marketplace.
2. Download **Device Linker** and restart Home Assistant.

New versions show up under **Settings > Updates**. Already installed Device Linker with
HACS? There's nothing to do: Home Assistant moves it into the Marketplace the
first time it starts on 2026.11.

### HACS (Home Assistant 2026.10 and older)

[![Open your Home Assistant instance and open this repository in HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=bisman-automations&repository=ha-device-linker&category=integration)

1. Open HACS and search for **Device Linker**, or select the button above to open this repository in HACS.
2. Download **Device Linker** and restart Home Assistant.

### Custom repository

If **Device Linker** does not appear in search:

1. In HACS open the menu, choose **Custom repositories**, and add `https://github.com/bisman-automations/ha-device-linker` as an **Integration**.
2. Download **Device Linker** and restart Home Assistant.

### Manual

1. Download `device_linker.zip` from the [latest release](https://github.com/bisman-automations/ha-device-linker/releases/latest).
2. Unzip it into `config/custom_components/device_linker/` and restart Home Assistant.

The zip is the integration folder itself (`manifest.json` is at the top of the archive), which is the same layout the Marketplace and HACS use.

## Setup

[![Open your Home Assistant instance and start setting up Device Linker.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=device_linker)

Select the button above, or go to **Settings > Devices & services > Add integration** and search for **Device Linker**. It is added once. Device Linker then looks for devices that might be the same hardware. Each match shows up as a discovered suggestion for you to confirm. Nothing is written onto a device that belongs to another integration until you confirm that suggestion or use **Add link**, unless you turn on **Link strong matches automatically**.

Each link is listed under the Device Linker entry, the way a group of devices is listed under one integration. A suggestion you confirm, a link you add yourself, and (only when that setting is on) a strong match Device Linker makes itself all appear there. To add one yourself, open **Device Linker** under **Settings > Devices & services** and choose **Add link**:

1. Choose the main device, the one that already has the MAC address. Each device is listed with its integration, and any MAC addresses already registered on it. Or choose **Manual MAC entry** when the address is not registered on a device yet. Devices already linked to another device aren't listed here or in the next step, whether Device Linker linked them or Home Assistant already shows them as linked. A note above the list names them, with the link each one is in (up to five, then how many more). To change a link, edit it.
2. Select one or more devices to link. You can pick several. Each must come from a different config entry than the main device and than each other. A device Home Assistant already shows as linked to the main device (because they share an identifier or connection, like the Ford integration and Ford Assistant sharing a VIN) is refused with its name, since there's nothing to add.
3. Confirm the MAC address. When the main device has registered addresses, they are listed and a single address is preselected. You can still type a different address. Colons and hyphens both work (`AA:BB:CC:DD:EE:FF` or `AA-BB-CC-DD-EE-FF`).

   No MAC address in common? Type another ID the devices share instead, such as a serial number or a VIN. Every device in the link gets it, the main device included, and Home Assistant shows them as linked. Something that looks like part of a MAC address (`AA:BB:CC`) is refused, so a typo doesn't become an ID by mistake.

The confirmation screen lists the selected device names. If the address is already in use, the error names the device that has it. Choose a different MAC or a different device.

To add devices to a link that's already there, choose **Add devices to an existing link** as the main device, pick the link, then the devices to add. They get the link's MAC address or ID. Devices already linked to another device, and devices from an integration already in that link, aren't listed.

**Upgrading from 1.x.** Each link used to be its own Device Linker entry. The first start after upgrading moves every one of them under a single Device Linker entry, keeping the devices, MAC addresses and titles. Nothing is unlinked along the way, and the old entries disappear.

## Editing and unlinking

Open **Device Linker** under **Settings > Devices & services**. Each link has its own menu.

- **Edit link** (the gear) lists every device in the link, including the main device the MAC address came from. The MAC address list shows each address next to the device it came from. Pick a different address and the device that has it becomes the main device; the others get that address instead. Removing a device from the list unlinks it. Removing the main device too, or typing an address none of them has, turns the link into a manual one.
- **Delete** unlinks every device on that link.

Device Linker removes a MAC connection only when it was the integration that added it, so an address another integration registered is left alone. Deleting the whole Device Linker entry unlinks every link.

A device you remove, and every device on a link you delete, is remembered. Device Linker will not link that pair again, including after a restart. The **Reset dismissed and unlinked** action forgets those pairs and any suggestion you ignored, then looks again. Only an administrator can run it, because forgetting an unlink lets those devices be linked again.

## How suggestions and automatic linking work

Once Device Linker is set up, it watches the device registry. **Automatic linking is off** until you turn it on. Every match is a suggestion you confirm, or a link you add yourself with **Add link**. Confirming a suggestion creates a normal link under the Device Linker entry. Device Linker does not add a MAC address or a shared ID to a device from another integration until you confirm, add the link yourself, or turn automatic linking on.

To let Device Linker make the strongest matches itself, open the Device Linker entry, choose **Configure**, then **Matching settings**, and turn on **Link strong matches automatically**. The setting says what it does: it writes a MAC address or a shared ID onto devices that belong to other integrations, without asking. It is off for a new install. If Matching settings was saved before, that saved choice is kept, on or off. An install that has been running but never saved the setting follows the new default and stops linking on its own. The matches show up as suggestions instead. Links you already have are left as they are.

With the setting on, a strong match is linked for you. The result is a normal link under the Device Linker entry, with the same kind of title as one you would add by hand: **Living Room TV (3 Devices Linked)**. Every link is named after its most trusted device (see **Preferred MAC address sources**), without a tag like "(BLE)", and counts every device in it. The title updates whenever devices are added or removed.

The anchor is the device that already has the MAC address, for example the UniFi client. Every other device in the match gets that address. Devices that share one anchor and one MAC are grouped onto one link rather than one link per pair. At most 10 devices are added automatically; any further matches stay as suggestions.

Matches are checked in this order:

1. **MAC address.** The strongest match. Device Linker compares MAC addresses on every device, from every integration, whether the address is stored as a connection or as an identifier. A UniFi client and the Shelly, ESPHome, or TV device for the same hardware match even when they are in different areas. Bluetooth addresses are included, and a Zigbee address that was made by extending a MAC (with `fffe` in the middle) matches that MAC. With automatic linking on, this match is linked. With it off, it is a suggestion you confirm.
2. **Other hardware identifiers.** A shared Zigbee address or serial number is next, also across areas. It is linked automatically, when automatic linking is on, only when Device Linker can turn it into one MAC address and one of the devices already has that address as a connection. Otherwise it stays a suggestion and asks you for the address.
3. **Names.** This is the match that matters when only one of the devices has a MAC. Names are compared without regard to case or punctuation. The area name, words such as light, switch, sensor, and plug, and common brand names (including UniFi, Apple, and Sonos) are set aside as whole words for the fuzzy score. An area called Room does not change a device named bedroom. Those words are not set aside for an exact name, so two devices that are both called the same thing still match when those words were the whole name.

   An exact name of more than one word can be linked automatically when automatic linking is on. **Living Room TV** qualifies. A device named only **TV** does not, even when both devices are in an area: that pair stays a suggestion, so a client called TV is not linked to every TV in the house. A tag such as "(BLE)" or "(Cloud)" does not count as another word. A similar name is never linked automatically, even with automatic linking on. **Deck Camera** and **G4 Deck Camera**, **Front Driveway** and **Front Driveway Camera**, and **North window** and **North porch** stay suggestions you confirm. **Link similar names automatically** and **Automatic name similarity** remain in Matching settings so a saved choice is not thrown away; turning them on does not write those links. Names that differ by a brand or a place, like **Living Room TV** and **Living Room Apple TV**, are still only suggestions.

A missing area does not block a name match. UniFi often leaves a client unassigned while the Apple TV, Sonos, or Shelly integration puts the same device in a room. Those two still match when the full name matches. So do two devices that both have no area. Two devices that are each assigned to a different area are not matched on name alone.

Devices in the same area are still suggested when neither has a MAC address. Other name pairs are compared when at least one of them has a MAC. That keeps a large list of devices without an address from being compared with itself, and it keeps a ceiling light and a ceiling in the same room visible as a suggestion.

A name is linked automatically only when automatic linking is on, the name is an exact match of two or more words, and exactly one of the devices has exactly one network MAC that Device Linker did not copy onto it. That device is the anchor. After **Living Room TV** is linked, the Apple TV has the UniFi address because Device Linker added it. A later device with the same name is added to the UniFi link. The Apple TV does not start a second link. If both devices already have different addresses, or neither has one, Device Linker asks you instead of guessing, unless the shared-ID rule below applies.

**UniFi example.** UniFi Network registers **Living Room TV** with a MAC connection and no area. The Apple TV integration registers **Living Room TV** in the Living Room and does not have a MAC. HomeKit or Shelly might register the same name again. With automatic linking on, Device Linker adds one link, **Living Room TV (N Devices Linked)**, anchored on the UniFi device, and copies the UniFi MAC onto the others. Home Assistant then shows them under **Linked devices**. The **Suggestions** sensor can still read 0, because there is nothing left to confirm. The new link and the repair are the result. With automatic linking off, the same devices are a discovered suggestion and the sensor counts them until you confirm or ignore.

A device is not linked or suggested when it is disabled, when it belongs to the same config entry (Home Assistant cannot put one MAC on two of that entry's devices), when the two devices already share a MAC connection, when it is a service rather than hardware (what an integration adds next to your devices, such as a Daily Routine routine, or any device of a service integration, such as Music Assistant's players; turn on **Include services** under **Matching settings** to link them too), or when you have already ignored or unlinked that pair. An existing link does not hide a different device: a third **Living Room TV** is added to the same link when automatic linking is on, or offered as a suggestion to join it when it is off.

Every match that is not linked on its own appears under **Settings > Devices & services** as a discovered integration: **Link X with Y?** Confirming it adds the link under the Device Linker entry. **Ignore** dismisses that pair and does not offer it again, including after a restart. To stop suggesting a device altogether, tick it under **Don't link: never suggest these devices again** on the suggestion. It goes on **Devices never suggested** in **Matching settings**, where you can take it off again.

A device that isn't linked yet but matches a device already in a link is offered to join that link instead: **Add X to Y (N Devices Linked)?** Confirming it adds the device to that link, with the link's MAC address or ID. It's offered once per device and link, whichever device in the link it matched, and not when the link already has a device from the same integration. A device that's already linked to another device is never offered for a new link. Every new, changed or deleted link, and every change to the settings, updates the suggestions straight away.

**Link strong matches automatically** stays off until you turn it on under **Configure**. The area rule above still applies.

The **Suggestions** sensor on the Device Linker device shows how many suggestions are still waiting. Its attributes list those suggestions (devices, reason, score, and whether the name was exact), the automatic links, and the time of the last scan. **Download diagnostics** on the integration shows the same, every link, and whether each was automatic or added by hand. MAC addresses are left out of both. The count stays at 0 when everything strong was linked, and Home Assistant does not move "last changed" while the count stays 0. The **last scan** attribute is the time to look at.

**Preferred MAC address sources** (in **Matching settings**) lists the integrations you trust to report a device's real MAC address, most trusted first. Out of the box that's network integrations such as UniFi. When a link has a choice of addresses, the one from the first integration on the list is picked: in suggestions, in **Add link**, and when two devices in an automatic match each have an address. That device becomes the main device and names the link. The order is the order you add them; to move one, remove it and add it again.

**Devices with no address.** Some devices never report a MAC address: a SwitchBot Cloud device, or a Bluetooth device reached through a hub, such as each channel of a relay switch. When two of them have the same name apart from a tag like "(BLE)" or "(Cloud)", and that name is more than one word, Device Linker can link them with an ID made from the name, such as `office-ceiling-fan`. That happens automatically when automatic linking is on; otherwise the suggestion fills in the ID. A one-word name stays a suggestion either way. Turn the shared-ID links off with **Link same names with a shared ID** in **Matching settings**.

**One chip, two addresses.** ESP32-based devices use one address for Wi-Fi and the next one or two for Bluetooth, so UniFi might see `…:88` while the device's own integration reports `…:8A`. Device Linker suggests those devices together, using the address from your most trusted MAC source. It's always a suggestion, never linked automatically. Turn it off with **Match a device's Wi-Fi and Bluetooth addresses**.

**One integration, one device per link.** Home Assistant won't let two devices of the same integration entry share an address or ID, so two Cloud devices from one account can't be in the same link. **Add link** and **Edit link** name the devices when that happens; put each in its own link.

**One device in two links.** Sometimes one integration has a device for each part and another has one device for the whole thing: SwitchBot (BLE) and SwitchBot Cloud have a left and a right curtain, while Matter has one device for the pair. The left and right parts can't share a link. Add **Matter** to **Integrations that can be in more than one link** in **Matching settings**, then put the Matter device in both links: one link for the right curtain and one for the left. Each link puts its own address on that device. Deleting one of the links takes off only that link's address.

**Confirmed links.** Each link has a **Confirmed** tickbox in **Edit link**. Device Linker never changes a confirmed link on its own, and you can't remove its devices or switch its address until you untick it. Links you make yourself start confirmed; automatic links don't. A confirmed link's name starts with ✅, such as **✅ Living Room TV (3 Devices Linked)**. Tick it on an automatic link you want to keep as it is.

**Recheck automatic links**, under **Configure**, lists the devices in automatic links that today's matching rules and your settings wouldn't link, for example after you raise the similarity settings. Nothing is ticked. Take out the ones you choose; each is remembered as unlinked so it isn't linked again. Confirmed links and links you made are never listed.

**Configure** on the Device Linker entry has three choices: **Matching settings**, **Recheck automatic links** and **Clean up leftover addresses**. **Matching settings** sets both similarity minimums (from 0.5 to 1) and can turn hardware matching, name matching, or automatic linking on. Similar names are always confirmed by you. **Rescan suggestions** looks again immediately, and **Reset dismissed and unlinked** forgets ignored suggestions and pairs you separated. Both are administrator actions. Registry updates are batched for a couple of seconds so a large UniFi refresh is scanned once. Device Linker also looks again after Home Assistant has finished starting, because other integrations may still be registering devices when Device Linker itself starts.

## Combined devices

Some hardware shows up in Home Assistant more than once: a curtain through Matter, Bluetooth and the cloud, or a plug through its own integration and Matter. Linking shows the copies together, but you still have three lights or three curtains to pick from. A **combined device** stands in for them with one.

On the Device Linker integration page, choose **Combine devices**, pick the link, and put the integrations in the order commands should try them: pick one for **1st (tried first)**, one for **2nd**, and so on, or **Don't use** for an integration that should never get commands. Device Linker adds one device with one entity for each light, switch (outlets and plugs), cover, lock and fan the copies share, and hides the copies, so dashboards, voice and automations see one. The combined device is named after the first copy's device with " (Combined)" after it, such as "Family Room TV Lights (Combined)".

- **Commands** go through the first integration you picked. If it's unavailable, the command fails, or the device doesn't show the change within a few seconds, the next one is tried. An integration you didn't pick is never sent commands.
- **The state** shown is whichever copy saw the last change, so a cloud copy that still shows an old state doesn't win over Bluetooth that just saw the change. The entity's `showing` attribute names that copy, and `entities` lists them all.
- **Commands are never copied** to the other integrations. It's one device, and a second command could undo the first or move a curtain twice. Instead, after a command the other copies are asked to read the device again, so they catch up on their own.
- **A power strip** gets one switch per outlet, paired by the outlets' names (Outlet 1, Outlet 2) across the integrations. Something only one integration has, such as a power sensor, is left as it is.
- **Change order** on the combined device shows the same places with the current order filled in. To move an integration up, pick it in an earlier place. Deleting the combined device (or its link, or Device Linker) shows the copies again. A copy you hid yourself stays hidden.

A new light or outlet that appears on one of the devices later is picked up a few seconds after Home Assistant adds it.

## Cleaning up leftover addresses


Deleting a link takes its MAC address or shared ID off the devices Device Linker added it to. Links made by versions before 1.3.0 didn't record which devices those were, so deleting one of them could leave the address behind, and Home Assistant keeps showing those devices as linked.

Choose **Configure** on the Device Linker entry, then **Clean up leftover addresses**. It lists every address that's still on a device but that no current link uses there, each with the device's integration and the other devices that share it. Tick the ones to remove and submit. If you remove a MAC address the device's own integration registered (UniFi registers its clients' MACs, for example), that integration adds it back on its next refresh, so a mistake does no harm.

## Troubleshooting

- **Devices still show as linked after deleting their link.** Use **Clean up leftover addresses** (see above).

- **A device is not listed.** It has to be registered by another integration, and it has to belong to a different config entry than the main device and the other devices you selected. A device with no config entry is not offered.
- **Two devices that are already linked were suggested.** Home Assistant links devices that share any identifier or connection. Device Linker no longer suggests those pairs; run **Rescan suggestions** and ignore any leftover discovery.
- **The devices are still separate.** Device Linker only adds a registry connection (or a shared ID). Home Assistant shows **Linked devices** for devices that share one. It does not combine their entities, states, or controls.
- **The MAC is already in use.** The confirm screen names the device that has it. Two devices from the same config entry cannot share a MAC address. Pick another address, or link a device from a different entry.
- **The Suggestions sensor stays at 0.** With automatic linking off, that means nothing is waiting to be confirmed. With it on, the strong matches became links, and a repair lists them. Open **Device Linker** under **Settings > Devices & services** and look for links named **… (N Devices Linked)**, and the **last scan** attribute on the sensor. A UniFi client with no area is included. Two devices assigned to different areas are not matched on name alone.
- **A device was linked and you do not want it.** Open **Device Linker**, choose **Edit link** on that link and remove the device, or delete the link. It will not be linked again. Run **Reset dismissed and unlinked** only when you want those pairs to be eligible again.
- **Two different devices were linked because their names were alike.** Open **Configure**, then **Recheck automatic links**, and take that device out, or edit the link and remove it. Similar names are no longer linked on their own. Please open an issue with the two names so the suggestion rule can be tightened.
- **A suggestion came back, or never appeared.** Ignored pairs and unlinked pairs stay that way until you reset them. Raise or lower the two similarity sliders under **Configure**, or turn the hardware, name, and automatic switches on. Then run **Rescan suggestions**. Devices that already share a MAC, or that sit on the same integration entry, are not suggested.
- **Diagnostics.** On the integration's page, open the menu and choose **Download diagnostics**. The file lists suggestions, every link, and how many connections each link added. The MAC address is removed. Review device names before you share the file.
- **Debug logs.** On the integration's page choose **Enable debug logging**, reproduce the problem, then **Disable debug logging** to download the log. Or add this to `configuration.yaml` and restart:

  ```yaml
  logger:
    logs:
      custom_components.device_linker: debug
  ```

- Report problems at [GitHub Issues](https://github.com/bisman-automations/ha-device-linker/issues). Check a log before you attach it.

## Development

Tests cover MAC address checking on its own, and the integration running inside Home Assistant: the setup, link and options flows, moving 1.x entries under one entry, adding, keeping, and removing the registry connection, and the UniFi case where one device has a MAC and no area and another integration has the same name.

The dark brand icons are rebuilt from the light icons with `python scripts/make_brand.py` (install Pillow first; it is not a dependency of the integration).

Tests run inside a real Home Assistant through [pytest-homeassistant-custom-component](https://github.com/MatthewFlamm/pytest-homeassistant-custom-component). You need Python 3.14.

```bash
python3.14 -m venv .venv && . .venv/bin/activate
pip install -r requirements_test.txt
ruff check . && ruff format --check .
pytest
```

To test against the oldest supported Home Assistant (2026.8), use Python 3.14 and `pip install -r requirements_test_min.txt` instead.

CI runs the same checks on every push and pull request, on both Home Assistant versions, plus hassfest, HACS validation, and the shared repo standards, using the workflows in [bisman-automations/.github](https://github.com/bisman-automations/.github). Releases are drafted from [CHANGELOG.md](CHANGELOG.md); see [CLAUDE.md](CLAUDE.md).

## License

MIT. See [LICENSE](LICENSE).
